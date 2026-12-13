# Margin Lab | Should Enterprise cap discounts at 4%?

**Tipu Sultan** · Power BI · DAX · SQL · Python · Commercial finance

Enterprise lost **$614,546** on **$19.61 million** of sales in the [Microsoft Financial Sample](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-financial-download). At a 4% discount ceiling, the segment would break even if it lost **1.31% of repriced volume** while costs stayed committed. The threshold is small enough to make a pilot worth running before a wider rollout.

![Interactive pricing calculator with the 4 percent cap and 2 percent volume loss scenario](docs/pricing.png)

**Try the calculator** · Download [index.html](docs/index.html) and open it locally. Move volume loss from 2% to 0%, then change the market. This standalone browser companion uses the same underlying data as the Power BI model. The image above shows the browser version.

**Explore the work** · [Power BI project](MarginLab.pbip) · [42 DAX measures](docs/measures.md) · [SQL sensitivity analysis](tools/stress.sql) · [Model and QA guide](docs/model.md) · [Executive summary](docs/overview.png)

## Decision brief

| Question | Finding | Action |
|---|---|---|
| Did performance improve? | In September–December, gross profit rose 40.15% from 2013 to 2014. Margin increased 35 basis points. | Compare the same months. The source contains only four months in 2013. |
| Where do losses cluster? | All 58 negative rows belong to Enterprise. The US has the largest exposure at $200,902.50 before gains. | Start with US quotes and review exception reasons. |
| What does a 4% ceiling change? | Every Enterprise row costs 96% of gross sales. The 58 repriced rows would each reach break-even at full volume. | Require review of discounts above 4% in a controlled pilot. |
| What could reverse the result? | At 2% lost volume and committed costs, the segment still loses $85,660. | Measure acceptance, lost units and avoidable costs before rollout. |

### Pricing sensitivity

| Ceiling | Volume loss on repriced rows | Enterprise profit | Change vs actual |
|---|---:|---:|---:|
| 15% (unchanged) | 0% | −$614,546 | $0 |
| 4% | 0% | $162,776 | +$777,321 |
| 4% | 1% | $38,558 | +$653,103 |
| 4% | 2% | −$85,660 | +$528,885 |

Dollar columns are rounded independently. A smaller loss still represents an improvement over current pricing. The scenario assumes uniform attrition on affected rows, unchanged gross prices and no cost relief. The data contains no rejected quotes or demand response. These are hypothetical outcomes.

**Pilot design.** Randomly assign eligible accounts within each market to review or usual pricing. Keep repeat quotes from each account in the same group. Compare gross profit per eligible opportunity, including declined quotes, and monitor acceptance and cancellations. Estimate uncertainty at the account level. A pilot would require new account and quote data.

## Open the Power BI project

Download the entire repository, extract it to a short Windows path and open **MarginLab.pbip** in [Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview). Choose **Home → Refresh**. The import model embeds its data. Python and database credentials are unnecessary for this step.

| Page | What to try |
|---|---|
| 01 Performance | Check $118.73M net sales, $16.89M gross profit and 14.23% margin. Select Enterprise. |
| 02 Profit bridge | Compare September–December by segment. Verify that each bridge residual equals zero. |
| 03 Loss exposure | Filter products and compare country rank with share of selected exposure. Right-click a country to drill through. |
| 04 Pricing stress test | Test a 4% ceiling at 0%, 1% and 2% volume loss. The defaults are 4% and 2%. |
| 05 Source details | Trace country results to the CSV using Source row. Clear inherited filters before switching markets. |

**Verification boundary.** Report JSON schemas, field bindings, source reconstruction, SQL and browser calculations were checked. Desktop rendering, refresh, DAX execution, drillthrough and role enforcement remain to be tested in Power BI Desktop. See the [acceptance checklist](docs/model.md).

## Reproduce the analysis

Use Python 3.12 and Node.js 20 or newer. The checks run offline with standard libraries. GitHub Actions runs them on pushes and pull requests.

```bash
python tools/check.py
```

The test suite compares 16 discount ceilings × 11 attrition levels × 6 market scopes against independently written SQL. It also checks the accounting identities, dimension joins, field bindings and bridge totals.

To rebuild from [financials.csv](data/financials.csv), close Desktop first. These commands overwrite generated definitions and the browser demo. Commit any manual edits first.

```bash
python tools/build_model.py
python tools/build_report.py
python tools/build_demo.py
python tools/check.py
```

The optional static executive summary uses pandas and Matplotlib via tools/preview.py. The calculator works as a standalone file or as a GitHub Pages site served from the docs folder. The public sample contains no private customer records.

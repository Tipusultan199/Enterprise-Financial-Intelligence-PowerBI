# Model, metrics and acceptance checks

## Source and grain

The [Microsoft Financial Sample](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-financial-download) contains 700 source records, 16 months, five markets, five segments and six products. A record is an aggregated sales observation. There is no order or customer ID. The Customers dimension describes segments only.

The [extract](../data/financials.csv) retains source order. The original workbook columns Date, Country, Product, Segment and Discount Band map to Month, Country, Product, Segment and Band. Gross Sales, Discounts, Sales, COGS and Profit map to Gross, Discount, Net, Cost and Profit. Month uses YYYY-MM and the United States label is shortened. The literal band None denotes zero discount. Monetary values retain four decimal places. Power Query adds a CSV line reference starting at 2, which depends on preserving row order.

## Semantic model

```mermaid
flowchart TD
    P[Period] --> F[Financials]
    M[Markets] --> F
    C[Customers] --> F
    B[Bands] --> F
    R[Products] --> F
    F --> S[Pricing measures]
    A[Policy] -.-> S
    D[Demand] -.-> S
```

Five one-to-many relationships filter the fact table in one direction. Each dimension contains a unique integer key. Policy and Demand are disconnected parameter tables read through SELECTEDVALUE. The model defaults to a 4% ceiling and 2% attrition if a single value is unavailable. The scenario applies only to Enterprise. Slicers are local to each page.

The [model builder](../tools/build_model.py) encodes the extract as embedded JSON. Power Query decodes each partition, sets types with the en-US locale and indexes the fact rows. This design supports an offline demo. Refresh reads the embedded snapshot. Editing the CSV requires rebuilding the model and calculator. For production, use a governed source and stable source record IDs.

## Metric definitions

- Gross margin divides total gross profit by total net sales. Loss exposure sums only the magnitude of negative contributions. The US has $200,902.50 of exposure and a net Enterprise loss of $175,135 after positive contributions.
- [Risk ranking](../tools/risk.sql) uses DENSE_RANK and cumulative window sums. In DAX, ALLSELECTED preserves external market filters. Rank applies at country scope.
- [Profit bridge](../tools/bridge.sql) compares September through December only. The DAX measures replace the month filter while retaining segment, product and market filters. The change equals gross sales growth in dollars less the increases in discounts and costs. The components are accounting effects. Gross sales includes changes in volume, mix and price.
- [Pricing](../tools/pricing.sql) applies the ceiling independently to each row. Discount savings equal the sum of positive differences between actual discount and capped discount.
- [Stress](../tools/stress.sql) subtracts the attrition rate times post-cap sales on changed rows from full-volume scenario profit. The 4% case exposes $12,421,800 in repriced sales. Dividing $162,775.625 by that amount gives the 1.31% threshold. A negative starting scenario or zero repriced sales produces a blank threshold. If costs vary with volume, this committed-cost assumption can overstate losses.

| September–December bridge | USD |
|---|---:|
| 2013 gross profit | 3,878,464.51 |
| Gross sales effect | +10,054,132.00 |
| Discount effect | −311,868.25 |
| Cost effect | −8,185,244.00 |
| 2014 gross profit | 5,435,484.26 |
| Residual | 0.00 |

## Acceptance checklist for Desktop

- [ ] Refresh the project and verify 700 records, $118,726,350.26 sales and $16,893,702.26 gross profit with filters cleared.
- [ ] Check the chart labels and table totals at normal zoom. Confirm that month labels run from 2013-09 to 2014-12.
- [ ] Right-click United States on the loss page, drill through to source details and verify the country filter. Check a CSV line against the corresponding report row.
- [ ] Run [desktop_checks.dax](../tools/desktop_checks.dax) in DAX Query View. Expect 176 parameter combinations and five bridge rows. Check the 4% ceiling with 2% attrition against −$85,660.375 before rounding.
- [ ] Under Modeling → View as, select Canada demo. Check that only Canada appears, net sales equal $24,887,654.885 before rounding and no other market appears on the details page. Exit the role and confirm that all five countries return.
- [ ] Use Performance Analyzer to record a cold page load and repeated filter changes. Save timings with Desktop version and machine details before claiming performance improvements.

The role is an example for a published semantic model. Anyone with the project files can read the entire public sample. The offline HTML also contains every Enterprise market. Neither file distribution nor the HTML enforces access control.

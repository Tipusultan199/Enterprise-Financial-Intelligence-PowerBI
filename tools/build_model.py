"""Rebuild the Power BI import model from the checked-in financial sample extract."""

import json, base64, csv, uuid
from pathlib import Path
from decimal import Decimal

root = Path(__file__).resolve().parents[1]
src = list(csv.DictReader((root / "data/financials.csv").open()))
tables = []
rels = []


def table(name, fields, rows):
    cols = [
        dict(name=k, sourceColumn=k, dataType=t, summarizeBy="none")
        for k, t in fields.items()
    ]
    blob = base64.b64encode(json.dumps(rows, separators=(",", ":")).encode()).decode()
    types = {"int64": "Int64.Type", "string": "type text", "decimal": "Currency.Type"}
    pairs = ", ".join('{"' + k + '", ' + types[t] + "}" for k, t in fields.items())
    expr = [
        "let",
        f'    Rows = Json.Document(Binary.FromText("{blob}", BinaryEncoding.Base64)),',
        "    Source = Table.FromRows(Rows, " + json.dumps(list(fields)) + "),",
        "    Typed = Table.TransformColumnTypes(Source, {" + pairs + '}, "en-US")',
        "in",
        "    Typed",
    ]
    tables.append(
        dict(
            name=name,
            columns=cols,
            partitions=[
                dict(name=name, mode="import", source=dict(type="m", expression=expr))
            ],
        )
    )


dims = {
    "Period": "Month",
    "Markets": "Country",
    "Products": "Product",
    "Customers": "Segment",
    "Bands": "Band",
}
fields = {}
lookup = {}
for name, key in dims.items():
    values = sorted({r[key] for r in src})
    lookup[key] = {v: i for i, v in enumerate(values, 1)}
    idcol = key + "Key"
    fields[idcol] = "int64"
    table(
        name, {idcol: "int64", key: "string"}, [[i, v] for v, i in lookup[key].items()]
    )
    tables[-1]["columns"][0]["isHidden"] = True
    rels.append(
        dict(
            name=str(uuid.uuid5(uuid.NAMESPACE_URL, name)),
            fromTable="Financials",
            fromColumn=idcol,
            toTable=name,
            toColumn=idcol,
        )
    )
table("Demand", {"Attrition": "decimal"}, [[i / 100] for i in range(11)])
tables[-1]["columns"][0]["formatString"] = "0%"
table("Policy", {"Cap": "decimal"}, [[i / 100] for i in range(16)])
tables[-1]["columns"][0]["formatString"] = "0%"
nums = ["Gross", "Discount", "Net", "Cost", "Profit"]
table(
    "Financials",
    {**fields, **dict.fromkeys(nums, "decimal")},
    [[lookup[k][r[k]] for k in dims.values()] + [r[k] for k in nums] for r in src],
)
for c in tables[-1]["columns"]:
    c["isHidden"] = True
# Add an explicit audit reference in Power Query after type conversion.
fact = tables[-1]
fact["columns"].append(
    dict(
        name="Source row",
        sourceColumn="Source row",
        dataType="int64",
        summarizeBy="none",
    )
)
query = fact["partitions"][0]["source"]["expression"]
query[-1] = '    Table.AddIndexColumn(Typed, "Source row", 2, 1, Int64.Type)'
money = "$#,0;($#,0);$0"
measures = tables[-1]["measures"] = []


def add(name, expr, fmt=money, folder="Performance"):
    measures.append(
        dict(name=name, expression=expr, formatString=fmt, displayFolder=folder)
    )


for n, k in zip(
    ["Gross sales", "Discounts", "Net sales", "Cost of goods", "Gross profit"], nums
):
    add(n, "SUM(Financials[" + k + "])")
add("Gross margin", "DIVIDE([Gross profit], [Net sales])", "0.00%;(0.00%);0.00%")
add("Discount rate", "DIVIDE([Discounts], [Gross sales])", "0.00%")
add(
    "Loss rows",
    "COALESCE(COUNTROWS(FILTER(Financials, Financials[Profit] < 0)), 0)",
    "#,0",
)
add("Loss exposure", "-SUMX(Financials, MIN(0, Financials[Profit]))")


def policy(n, e, f=money):
    add(n, e, f, "Enterprise pricing")


policy("Selected cap", "SELECTEDVALUE(Policy[Cap], 0.04)", "0%")
policy(
    "Enterprise profit",
    'CALCULATE([Gross profit], KEEPFILTERS(Customers[Segment] = "Enterprise"))',
)
policy(
    "Discount savings",
    'VAR CeilingRate = [Selected cap] RETURN CALCULATE(SUMX(Financials, MAX(0, Financials[Discount] - Financials[Gross] * CeilingRate)), KEEPFILTERS(Customers[Segment] = "Enterprise"))',
)
policy("Scenario profit", "[Enterprise profit] + [Discount savings]")
policy(
    "Affected rows",
    'VAR CeilingRate = [Selected cap] RETURN COALESCE(COUNTROWS(FILTER(Financials, RELATED(Customers[Segment]) = "Enterprise" && Financials[Discount] > Financials[Gross] * CeilingRate)), 0)',
    "#,0",
)
pct = "0.00%;(0.00%);0.00%"


def bridge(n, e, f=money):
    add(n, e, f, "Matched months")


for year in (2013, 2014):
    for metric, alias in [
        ("Gross sales", "Gross"),
        ("Discounts", "Discount"),
        ("Cost of goods", "Cost"),
        ("Net sales", "Sales"),
        ("Gross profit", "Profit"),
    ]:
        bridge(
            f"{alias} {year}",
            f"CALCULATE([{metric}], FILTER(ALL('Period'), 'Period'[Month] >= \"{year}-09\" && 'Period'[Month] <= \"{year}-12\"))",
        )
bridge("Sales growth", "DIVIDE([Sales 2014] - [Sales 2013], [Sales 2013])", pct)
bridge("Profit change", "[Profit 2014] - [Profit 2013]")
bridge("Profit growth", "DIVIDE([Profit change], [Profit 2013])", pct)
bridge("Gross effect", "[Gross 2014] - [Gross 2013]")
bridge("Discount effect", "[Discount 2013] - [Discount 2014]")
bridge("Cost effect", "[Cost 2013] - [Cost 2014]")
bridge(
    "Bridge residual",
    "[Profit change] - [Gross effect] - [Discount effect] - [Cost effect]",
)
bridge(
    "Margin delta bp",
    "IF([Sales 2013] > 0 && [Sales 2014] > 0, 10000 * (DIVIDE([Profit 2014], [Sales 2014]) - DIVIDE([Profit 2013], [Sales 2013])))",
    "+#,0;-#,0;0",
)
add(
    "Market rank",
    "IF(ISINSCOPE(Markets[Country]), RANKX(ALLSELECTED(Markets[Country]), [Loss exposure], , DESC, DENSE))",
    "0",
    "Risk",
)
add(
    "Exposure share",
    "DIVIDE([Loss exposure], CALCULATE([Loss exposure], ALLSELECTED(Markets[Country])))",
    pct,
    "Risk",
)
add("Source rows", "COUNTROWS(Financials)", "#,0", "Risk")
add("Loss rate", "DIVIDE([Loss rows], [Source rows])", pct, "Risk")
policy("Selected attrition", "SELECTEDVALUE(Demand[Attrition], 0.02)", "0%")
policy(
    "Repriced sales",
    'VAR RateLimit = [Selected cap] RETURN CALCULATE(SUMX(Financials, IF(Financials[Discount] > Financials[Gross] * RateLimit, Financials[Gross] * (1 - RateLimit), 0)), KEEPFILTERS(Customers[Segment] = "Enterprise"))',
)
policy("Revenue at risk", "[Repriced sales] * [Selected attrition]")
policy("Stressed profit", "[Scenario profit] - [Revenue at risk]")
policy("Net improvement", "[Stressed profit] - [Enterprise profit]")
policy(
    "Break-even attrition",
    "IF([Scenario profit] >= 0, DIVIDE([Scenario profit], [Repriced sales]))",
    pct,
)
roles = [
    dict(
        name="Canada demo",
        modelPermission="read",
        tablePermissions=[
            dict(name="Markets", filterExpression='[Country] = "Canada"')
        ],
    )
]
(root / "docs/measures.md").write_text(
    "# DAX measure catalog\n\n"
    + "\n".join(
        f"## {m['name']}\n\n{m['displayFolder']}\n\n```dax\n{m['expression']}\n```\n"
        for m in measures
    )
)
print(len(measures), "measures")
out = root / "MarginLab.SemanticModel/model.bim"
out.parent.mkdir(exist_ok=True)
out.write_text(
    json.dumps(
        dict(
            compatibilityLevel=1601,
            model=dict(
                culture="en-US",
                defaultPowerBIDataSourceVersion="powerBI_V3",
                sourceQueryCulture="en-US",
                tables=tables,
                relationships=rels,
                roles=roles,
            ),
        ),
        indent=2,
    )
    + "\n"
)

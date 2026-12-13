"""Check input, embedded data, visual bindings and the pricing benchmarks without Desktop."""

from pathlib import Path
import csv, sqlite3, json, base64, re
from decimal import Decimal as D

root = Path(__file__).resolve().parents[1]
rows = list(csv.reader((root / "data/financials.csv").open()))[1:]
assert len(rows) == 700 and len(set(r[0] for r in rows)) == 16
model = json.loads((root / "MarginLab.SemanticModel/model.bim").read_text())["model"]
tables = {t["name"]: t for t in model["tables"]}


def unpack(t):
    expression = t["partitions"][0]["source"]["expression"][1]
    return json.loads(base64.b64decode(expression.split('"')[1]))


maps = [dict(unpack(tables[r["toTable"]])) for r in model["relationships"]]
assert [
    [m[k] for m, k in zip(maps, r[:5])] + r[5:] for r in unpack(tables["Financials"])
] == rows
assert [v[0] for v in unpack(tables["Policy"])] == [i / 100 for i in range(16)]


def bindings(o):
    if isinstance(o, list):
        for x in o:
            bindings(x)
    if isinstance(o, dict):
        for name, body in o.items():
            if name in ["Measure", "Column"]:
                t = tables[body["Expression"]["SourceRef"]["Entity"]]
                assert body["Property"] in [x["name"] for x in t[name.lower() + "s"]]
            bindings(body)


visuals = list(root.rglob("visual.json"))
assert len(visuals) == 58
for v in visuals:
    bindings(json.loads(v.read_text()))
db = sqlite3.connect(":memory:")
db.execute(
    "CREATE TABLE financials(month, country, product, segment, band, gross, discount, net, cost, profit)"
)
for row in rows:
    g, d, n, c, p = [int(D(x) * 10000) for x in row[5:]]
    assert g - d == n and n - c == p
    if row[3] == "Enterprise":
        assert c * 100 == g * 96
    if p < 0:
        assert row[3] == "Enterprise"
    db.execute(
        "INSERT INTO financials VALUES (?,?,?,?,?,?,?,?,?,?)", row[:5] + [g, d, n, c, p]
    )
assert db.execute(
    "SELECT SUM(net), SUM(profit), SUM(profit<0) FROM financials"
).fetchone() == (1187263502600, 168937022600, 58)
results = db.execute((root / "tools/pricing.sql").read_text()).fetchall()
assert results[4] == (4, 58, 777321.25, 162775.625)
assert results[15] == (15, 0, 0, -614545.625)
assert all(a[3] >= b[3] for a, b in zip(results, results[1:]))
for r in results:
    print("%2d%%   %2d changed   savings %12.3f   profit %12.3f" % r)
print("PASS | 700 source rows | 58 visual definitions | 16 caps")
import subprocess


def query(name):
    return db.execute((root / f"tools/{name}.sql").read_text()).fetchall()


bridge = query("bridge")
assert len(bridge) == 5 and all(r[-1] == 0 for r in bridge)
assert [sum(r[i] for r in bridge) for i in range(1, 6)] == [
    38784645100,
    100541320000,
    -3118682500,
    -81852440000,
    54354842600,
]
risk = query("risk")
assert (
    len(risk) == 5
    and risk[0][:3] == ("United States", 1, 200902.5)
    and risk[-1][-1] == 1
)
assert (
    db.execute("SELECT SUM(net) FROM financials WHERE country='Canada'").fetchone()[0]
    == 248876548850
)
assert model["roles"][0]["tablePermissions"] == [
    {"name": "Markets", "filterExpression": '[Country] = "Canada"'}
]
assert len(tables["Financials"]["measures"]) == 42
assert len(list(root.rglob("page.json"))) == 5
assert len(set(tuple(row) for row in rows)) == 700
assert all("" not in row for row in rows)
assert [v[0] for v in unpack(tables["Demand"])] == [i / 100 for i in range(11)]
stress = query("stress")
assert len(stress) == 1056
assert [r for r in stress if r[:3] == ("", 4, 2)] == [("", 4, 2, 58, -85660.375)]
for m, c, l, n, p in stress:
    if not m and not l:
        assert results[c][3] == p
subprocess.run(
    ["node", str(root / "tools/test_demo.js")],
    input=json.dumps(stress),
    text=True,
    check=True,
)
print("PASS | bridge, market ranking, role definition and scenario reconciliation")

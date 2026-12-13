import csv, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = []
for r in csv.DictReader((root / "data/financials.csv").open()):
    if r["Segment"] == "Enterprise":
        rows.append(
            dict(
                Country=r["Country"],
                Product=r["Product"],
                **{k: float(r[k]) for k in ["Profit", "Gross", "Discount"]}
            )
        )
(root / "docs/index.html").write_text(
    (root / "tools/demo.template")
    .read_text()
    .replace("__ROWS__", json.dumps(rows).replace("<", r"\u003c"))
)

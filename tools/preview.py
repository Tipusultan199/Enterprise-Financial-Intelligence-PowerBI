from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

root = Path(__file__).resolve().parents[1]
d = pd.read_csv(root / "data/financials.csv", keep_default_na=False)
e = d[d.Segment == "Enterprise"]
navy, teal, red, muted = "#112E47", "#007D74", "#BD4938", "#536B80"
fig = plt.figure(figsize=(14, 8), facecolor="#EFF4F6")


def text(x, y, s, size=12, c=navy, w="normal"):
    fig.text(x, y, s, fontsize=size, color=c, weight=w)


def box(x, y, w, h, c="white"):
    fig.add_artist(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.006,rounding_size=0.014",
            transform=fig.transFigure,
            facecolor=c,
            edgecolor="none",
            zorder=-1,
        )
    )


text(0.04, 0.93, "MARGIN LAB     /     COMMERCIAL FINANCE", 11, teal, "bold")
text(0.725, 0.93, "SEP 2013 – DEC 2014    /    SAMPLE DATA", 10, muted)
text(0.038, 0.847, "Where do discounts erase gross profit?", 28, navy, "bold")
for i, (label, val) in enumerate(
    [
        ("Net sales", f"${d.Net.sum()/1e6:.2f}M"),
        ("Gross profit", f"${d.Profit.sum()/1e6:.2f}M"),
        ("Gross margin", f"{d.Profit.sum()/d.Net.sum():.2%}"),
        ("Enterprise loss", f"${-e.Profit.sum()/1000:,.1f}K"),
    ]
):
    x = 0.04 + 0.234 * i
    box(x, 0.657, 0.214, 0.142)
    text(x + 0.016, 0.748, label, 12, muted)
    text(x + 0.016, 0.683, val, 23, red if i == 3 else navy, "bold")
for x, t, sub in [
    (0.04, "Gross profit by segment", "USD millions   /   all markets"),
    (
        0.512,
        "Enterprise profit by discount cap",
        "USD thousands   /   fixed volume and cost",
    ),
]:
    box(x, 0.205, 0.445, 0.415)
    text(x + 0.014, 0.565, t, 16, navy, "bold")
    text(x + 0.014, 0.528, sub, 11, muted)
a = fig.add_axes([0.165, 0.239, 0.302, 0.265])
g = d.groupby("Segment").Profit.sum().sort_values() / 1e6
a.barh(range(5), g, color=[red] + [teal] * 4, height=0.55)
a.axvline(0, color=muted, lw=0.8)
a.set_xlim(-1.3, 14)
for i, (n, v) in enumerate(g.items()):
    a.text(-1.5, i, n, ha="right", va="center", color=navy, fontsize=11)
    a.text(
        max(v, 0) + 0.22,
        i,
        f"{v:.2f}",
        va="center",
        color=red if v < 0 else navy,
        fontsize=11,
    )
a.axis("off")
b = fig.add_axes([0.538, 0.265, 0.396, 0.243])
caps = range(2, 10)
p = [
    (e.Profit.sum() + (e.Discount - e.Gross * k / 100).clip(lower=0).sum()) / 1000
    for k in caps
]
b.bar(caps, p, color=[teal if v >= 0 else red for v in p], width=0.62)
b.axhline(0, color=muted, lw=0.8)
b.set_ylim(-490, 620)
for k, v in zip(caps, p):
    b.text(
        k,
        v + (35 if v >= 0 else -83),
        f"{v:+.0f}",
        ha="center",
        color=navy,
        fontsize=11,
    )
b.set_xticks(list(caps), [f"{k}%" for k in caps])
b.tick_params(length=0, colors=muted, labelsize=11)
b.set_yticks([])
b.spines[:].set_visible(False)
box(0.04, 0.038, 0.917, 0.125, navy)
text(0.059, 0.112, "All 58 loss-making rows came from Enterprise.", 15, "white", "bold")
text(
    0.059,
    0.065,
    "A 4% cap would bring those rows to break-even and lift segment profit to $163K if volume and costs stayed fixed.",
    12,
    "#D7EAEF",
)
fig.savefig(root / "docs/overview.png", dpi=150)

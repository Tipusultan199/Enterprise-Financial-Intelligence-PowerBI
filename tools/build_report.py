from pathlib import Path
import json, hashlib

root = Path(__file__).resolve().parents[1]
r = root / "MarginLab.Report"
d = r / "definition"
SCHEMAS = {
    "semanticQuery": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/semanticQuery/1.3.0/schema.json",
    "filterConfiguration": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/filterConfiguration/1.1.0/schema.embedded.json",
    "pbipProperties": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "versionMetadata": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
    "pagesMetadata": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
    "visualContainer": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json",
    "page": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.4.0/schema.json",
    "pbir": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
    "formattingObjectDefinitions": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/formattingObjectDefinitions/1.3.0/schema.json",
    "visualConfiguration": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualConfiguration/2.1.0/schema.embedded.json",
    "report": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/2.1.0/schema.json",
    "definitionProperties": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
}


def save(path, schema=None, **kw):
    path.parent.mkdir(exist_ok=True, parents=True)
    if schema:
        kw = {"$schema": SCHEMAS[schema], **kw}
    path.write_text(json.dumps(kw, indent=2) + "\n")


save(
    root / "MarginLab.pbip",
    "pbipProperties",
    version="1.0",
    artifacts=[dict(report=dict(path=r.name))],
    settings=dict(enableAutoRecovery=True),
)
save(
    root / "MarginLab.SemanticModel/definition.pbism",
    "definitionProperties",
    version="1.0",
    settings={},
)
save(
    r / "definition.pbir",
    "pbir",
    version="4.0",
    datasetReference=dict(byPath=dict(path="../MarginLab.SemanticModel")),
)
save(d / "version.json", "versionMetadata", version="2.0.0")
save(
    r / "StaticResources/RegisteredResources/Margin.json",
    name="Margin Lab",
    dataColors=["#087F79", "#355887", "#D36147", "#E3AD43", "#768DA5"],
    foreground="#142E49",
    background="#FFFFFF",
    tableAccent="#087F79",
)
save(
    d / "report.json",
    "report",
    themeCollection=dict(
        baseTheme=dict(
            name="CY24SU10", reportVersionAtImport="5.59", type="SharedResources"
        ),
        customTheme=dict(
            name="Margin.json", reportVersionAtImport="5.59", type="RegisteredResources"
        ),
    ),
    resourcePackages=[
        dict(
            name="RegisteredResources",
            type="RegisteredResources",
            items=[dict(name="Margin.json", path="Margin.json", type="CustomTheme")],
        )
    ],
)


def uid(s):
    return hashlib.sha1(s.encode()).hexdigest()[:20]


pages = [
    "01   Performance",
    "02   Profit bridge",
    "03   Loss exposure",
    "04   Pricing stress test",
    "05   Source details",
]
save(
    d / "pages/pages.json",
    "pagesMetadata",
    pageOrder=list(map(uid, pages)),
    activePageName=uid(pages[0]),
)


def lit(s):
    return dict(expr=dict(Literal=dict(Value=s)))


def color(s):
    return dict(solid=dict(color=lit("'" + s + "'")))


def obj(**kw):
    return [dict(properties=kw)]


def proj(s):
    t, k = s.split(".") if "." in s else ("Financials", s)
    return dict(
        field={
            ("Measure" if "." not in s else "Column"): dict(
                Expression=dict(SourceRef=dict(Entity=t)), Property=k
            )
        },
        queryRef=t + "." + k,
        nativeQueryRef=k,
    )


def visual(kind, title, x, y, w, h, **roles):
    global z
    z += 1
    name = uid(page + title)
    v = dict(visualType=kind, drillFilterOtherVisuals=True)
    if roles:
        v["query"] = dict(
            queryState={
                k: dict(projections=list(map(proj, items)))
                for k, items in roles.items()
            }
        )
    v["visualContainerObjects"] = dict(
        title=obj(
            show=lit("true"),
            text=lit("'" + title + "'"),
            fontSize=lit("12D"),
            fontColor=color("#183554"),
        ),
        background=obj(
            show=lit("true"), color=color("#FFFFFF"), transparency=lit("0D")
        ),
        border=obj(show=lit("true"), color=color("#DBE5EC"), radius=lit("9D")),
    )
    if kind == "textbox":
        v["visualContainerObjects"] = {}
        v["objects"] = objtext = dict(
            general=obj(
                paragraphs=[
                    dict(
                        textRuns=[
                            dict(
                                value=title,
                                textStyle=dict(
                                    fontSize="16pt" if y < 80 else "11pt",
                                    fontWeight="bold",
                                    color="#153552",
                                ),
                            )
                        ]
                    )
                ]
            )
        )
    if kind == "card":
        v["objects"] = dict(
            labels=obj(fontSize=lit("24D"), color=color("#087F79")),
            categoryLabels=obj(show=lit("false")),
        )
    if kind == "slicer":
        v["objects"] = dict(
            data=obj(mode=lit("'Dropdown'")),
            header=obj(show=lit("false")),
            selection=obj(
                singleSelect=lit(
                    "true" if title in ("Discount cap", "Attrition") else "false"
                )
            ),
        )
    if kind == "lineChart":
        v["query"]["sortDefinition"] = dict(
            sort=[
                dict(field=proj(roles["Category"][0])["field"], direction="Ascending")
            ]
        )
    save(
        folder / "visuals" / name / "visual.json",
        "visualContainer",
        name=name,
        position=dict(x=x, y=y, width=w, height=h, z=z * 1000, tabOrder=z * 1000),
        visual=v,
    )


for i, page in enumerate(pages):
    folder = d / "pages" / uid(page)
    z = 0
    extra = {}
    if i == 4:
        field = proj("Markets.Country")["field"]
        extra = dict(
            filterConfig=dict(
                filters=[
                    dict(
                        name=uid("marketfilter"),
                        field=field,
                        type="Categorical",
                        howCreated="Drillthrough",
                    )
                ]
            ),
            pageBinding=dict(
                name=uid("drill"),
                type="Drillthrough",
                parameters=[
                    dict(
                        name=uid("country"),
                        boundFilter=uid("marketfilter"),
                        fieldExpr=field,
                    )
                ],
            ),
        )
    save(
        folder / "page.json",
        "page",
        name=uid(page),
        displayName=page,
        displayOption="FitToPage",
        width=1280,
        height=760,
        objects=dict(background=obj(color=color("#F2F6F9"), transparency=lit("0D"))),
        **extra
    )
    visual("textbox", page, 18, 20, 470, 54)
    slicers = ["Markets.Country", "Products.Product", "Customers.Segment"]
    if i == 3:
        slicers = ["Markets.Country", "Policy.Cap", "Demand.Attrition"]
    if i == 2:
        slicers = ["Markets.Country", "Products.Product", "Bands.Band"]
    if i == 4:
        slicers = ["Period.Month", "Products.Product", "Customers.Segment"]
    for j, k in enumerate(slicers):
        visual(
            "slicer",
            "Discount cap" if k == "Policy.Cap" else k.split(".")[1],
            500 + j * 255,
            10,
            244,
            74,
            Values=[k],
        )
    cards = [
        ["Net sales", "Gross profit", "Gross margin", "Loss rows"],
        ["Sales growth", "Profit change", "Profit growth", "Margin delta bp"],
        ["Loss exposure", "Loss rows", "Loss rate", "Gross profit"],
        [
            "Enterprise profit",
            "Scenario profit",
            "Stressed profit",
            "Break-even attrition",
        ],
        ["Source rows", "Net sales", "Gross profit", "Gross margin"],
    ][i]
    for j, k in enumerate(cards):
        visual("card", k, 16 + j * 315, 98, 303, 104, Values=[k])

    def left(title, x, *metrics, kind="clusteredBarChart"):
        visual(kind, title, 16, 216, 618, 265, Category=[x], Y=list(metrics))

    def right(title, x, *metrics):
        visual(
            "clusteredBarChart",
            title,
            646,
            216,
            618,
            265,
            Category=[x],
            Y=list(metrics),
        )

    def table(title, *cols):
        visual("tableEx", title, 16, 493, 1248, 217, Values=list(cols))

    if i == 0:
        left("Monthly gross profit", "Period.Month", "Gross profit", kind="lineChart")
        right("Gross profit by segment", "Customers.Segment", "Gross profit")
        table(
            "Product performance",
            "Products.Product",
            "Net sales",
            "Discounts",
            "Gross profit",
            "Gross margin",
            "Discount rate",
            "Loss rows",
            "Loss exposure",
        )
        note = "September 2013 – December 2014   /   Use the next page to compare the four months available in both years."
    if i == 1:
        left(
            "September–December profit by segment",
            "Customers.Segment",
            "Profit 2013",
            "Profit 2014",
        )
        right("Profit change by country", "Markets.Country", "Profit change")
        table(
            "September–December profit bridge   /   USD",
            "Customers.Segment",
            "Profit 2013",
            "Gross effect",
            "Discount effect",
            "Cost effect",
            "Profit 2014",
            "Bridge residual",
        )
        note = "Only September–December is compared. Effects add to the profit change. A zero residual confirms reconciliation."
    if i == 2:
        left("Loss exposure by country", "Markets.Country", "Loss exposure")
        right("Loss exposure by product", "Products.Product", "Loss exposure")
        table(
            "Market priority   /   right-click a country to drill through",
            "Markets.Country",
            "Market rank",
            "Exposure share",
            "Loss exposure",
            "Loss rows",
            "Source rows",
            "Loss rate",
            "Gross profit",
        )
        note = "Exposure sums losses before offsetting gains. Rank and share use selected countries. A row represents a source record."
    if i == 3:
        left(
            "Enterprise profit by market",
            "Markets.Country",
            "Enterprise profit",
            "Stressed profit",
        )
        right(
            "Savings and lost revenue",
            "Products.Product",
            "Discount savings",
            "Revenue at risk",
        )
        table(
            "Enterprise only   /   scenario profit assumes full volume",
            "Products.Product",
            "Selected cap",
            "Selected attrition",
            "Affected rows",
            "Discount savings",
            "Scenario profit",
            "Stressed profit",
            "Net improvement",
        )
        note = "Defaults are 4% cap and 2% attrition. Only repriced sales lose volume. All costs stay committed. Blank threshold means no valid crossing."
    if i == 4:
        visual(
            "tableEx",
            "Source detail   /   row number in financials.csv",
            16,
            216,
            1248,
            494,
            Values=[
                "Financials.Source row",
                "Period.Month",
                "Markets.Country",
                "Products.Product",
                "Customers.Segment",
                "Bands.Band",
                "Gross sales",
                "Discounts",
                "Net sales",
                "Cost of goods",
                "Gross profit",
            ],
        )
        note = "Use page tabs to return. Clear inherited drillthrough filters in the Filters pane before reviewing a different market."
    visual("textbox", note, 16, 716, 1240, 42)

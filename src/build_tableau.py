"""Package a Tableau workbook using the aggregate dashboard CSV.

The workbook uses Tableau's XML format and a bundled text connection.
Open it in Tableau Desktop to confirm rendering in your installed version.
"""

import csv
import io
import uuid
import xml.etree.ElementTree as ET
import zipfile

from analyze_challenge import ROOT

DS = "federated.nightowl"
CSV_NAME = "night_owl_metrics.csv"
FIELDS = {
    "city": "string", "week": "integer", "hour": "integer", "band": "string",
    "experiment_group": "string", "orders": "integer", "gmv": "real",
    "net_gmv": "real", "net_revenue": "real", "rider_cost": "real",
    "packaging_cost": "real", "store_cost": "real", "on_time_orders": "integer",
    "contribution": "real",
}
DIMS = {"city", "week", "hour", "band", "experiment_group"}
FILTERS = ["city", "week", "band", "hour", "experiment_group"]
USER_NS = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", USER_NS)
CALCS = {
    "CM per order": "IF SUM([orders]) > 0 THEN SUM([contribution]) / SUM([orders]) END",
    "Night CM per order": (
        'IF SUM(IF [band] = "Night" THEN [orders] ELSE 0 END) > 0 THEN '
        'SUM(IF [band] = "Night" THEN [contribution] ELSE 0 END) / '
        'SUM(IF [band] = "Night" THEN [orders] ELSE 0 END) END'
    ),
    "On time rate": "IF SUM([orders]) > 0 THEN SUM([on_time_orders]) / SUM([orders]) END",
}
SHEETS = ["Night economics by city", "Contribution by hour", "Orders by week", "On time by band"]


def add(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def field_ref(name):
    if name in CALCS:
        return f"[{DS}].[usr:{name}:qk]"
    suffix = "nk" if FIELDS[name] == "string" else "ok" if name in DIMS else "qk"
    derivation = "none" if name in DIMS else "sum"
    return f"[{DS}].[{derivation}:{name}:{suffix}]"


def column(parent, name):
    if name in CALCS:
        col = add(parent, "column", datatype="real", name=f"[{name}]", role="measure", type="quantitative")
        add(col, "calculation", **{"class": "tableau", "formula": CALCS[name]})
    else:
        kind = FIELDS[name]
        add(parent, "column", datatype=kind, name=f"[{name}]",
            role="dimension" if name in DIMS else "measure",
            type=("nominal" if kind == "string" else "ordinal") if name in DIMS else "quantitative")


def instance(parent, name):
    ref = field_ref(name).split("].[", 1)[1][:-1]
    if name in CALCS:
        derivation, typ = "User", "quantitative"
    elif name in DIMS:
        derivation, typ = "None", "nominal" if FIELDS[name] == "string" else "ordinal"
    else:
        derivation, typ = "Sum", "quantitative"
    add(parent, "column-instance", column=f"[{name}]", derivation=derivation,
        name=f"[{ref}]", pivot="key", type=typ)


def simple_id(parent, name):
    value = str(uuid.uuid5(uuid.NAMESPACE_URL, "zippto-night-owl/" + name)).upper()
    add(parent, "simple-id", uuid="{" + value + "}")


def datasource(root):
    ds = add(add(root, "datasources"), "datasource", caption="Night Owl metrics",
             inline="true", name=DS, version="18.1")
    conn = add(ds, "connection", **{"class": "federated"})
    named = add(add(conn, "named-connections"), "named-connection",
                caption="Night Owl metrics", name="textscan.nightowl")
    add(named, "connection", **{"class": "textscan", "directory": "Data", "filename": CSV_NAME,
                                "password": "", "server": ""})
    rel = add(conn, "relation", connection="textscan.nightowl", name=CSV_NAME,
              table="[night_owl_metrics#csv]", type="table")
    cols = add(rel, "columns", character_set="UTF-8", header="yes", locale="en_US", separator=",")
    for i, (name, kind) in enumerate(FIELDS.items()):
        add(cols, "column", datatype=kind, name=name, ordinal=i)
    records = add(conn, "metadata-records")
    for i, (name, kind) in enumerate(FIELDS.items()):
        rec = add(records, "metadata-record", **{"class": "column"})
        for tag, value in [
            ("remote-name", name), ("remote-type", {"string": "129", "integer": "20", "real": "5"}[kind]),
            ("local-name", f"[{name}]"), ("parent-name", f"[{CSV_NAME}]"), ("remote-alias", name),
            ("ordinal", str(i)), ("local-type", kind), ("aggregation", "Count" if kind == "string" else "Sum"),
            ("contains-null", "true"),
        ]:
            add(rec, tag).text = value
    for name in [*FIELDS, *CALCS]:
        column(ds, name)


def worksheet(parent, name, row, col, mark, color=None):
    ws = add(parent, "worksheet", name=name)
    table = add(ws, "table")
    view = add(table, "view")
    add(add(view, "datasources"), "datasource", caption="Night Owl metrics", name=DS)
    deps = add(view, "datasource-dependencies", datasource=DS)
    for field in [*FIELDS, *CALCS]:
        column(deps, field)
    for field in [*sorted(DIMS), *[f for f in FIELDS if f not in DIMS], *CALCS]:
        instance(deps, field)
    for index, field in enumerate(FILTERS, start=1):
        ref = field_ref(field)
        filt = add(view, "filter", **{"class": "categorical", "column": ref, "filter-group": str(index)})
        add(filt, "groupfilter", function="level-members", level=f"[{ref.split('].[', 1)[1]}",
            **{f"{{{USER_NS}}}ui-enumeration": "all", f"{{{USER_NS}}}ui-marker": "enumerate"})
    slices = add(view, "slices")
    for field in FILTERS:
        add(slices, "column").text = field_ref(field)
    add(view, "aggregation", value="true")
    add(table, "style")
    pane = add(add(table, "panes"), "pane", selection_relaxation_option="selection-relaxation-allow")
    add(add(pane, "view"), "breakdown", value="auto")
    add(pane, "mark", **{"class": mark})
    enc = add(pane, "encodings")
    if color:
        add(enc, "color", column=field_ref(color))
    add(table, "rows").text = field_ref(row) if row else ""
    add(table, "cols").text = field_ref(col) if col else ""
    simple_id(ws, name)


def dashboard(root):
    dash = add(add(root, "dashboards"), "dashboard", name="Night Owl overview")
    add(dash, "size", maxheight="820", maxwidth="1200", minheight="820", minwidth="1200")
    zones = add(dash, "zones")
    base = add(zones, "zone", id="0", type_v2="layout-basic", x=0, y=0, w=100000, h=100000)
    def zone(i, x, y, w, h, **attrs):
        return add(base, "zone", id=i, x=x, y=y, w=w, h=h, **attrs)
    title = zone(1, 1000, 500, 98000, 7000, type_v2="text")
    add(add(title, "formatted-text"), "run", fontsize="22", fontcolor="#142638").text = "Zippto Night Owl | Launch economics"
    for i, (name, x, y) in enumerate([
        (SHEETS[0], 1000, 8500), (SHEETS[1], 41000, 8500),
        (SHEETS[2], 1000, 52500), (SHEETS[3], 41000, 52500),
    ], start=2):
        zone(i, x, y, 39000, 42500, name=name)
    for i, field in enumerate(FILTERS, start=6):
        zone(i, 81000, 9000 + (i - 6) * 11000, 18000, 10000,
             name=SHEETS[0], param=field_ref(field), mode="checkdropdown", type_v2="filter")
    simple_id(dash, "Night Owl overview")


def main():
    root = ET.Element("workbook", {"original-version": "26.3", "version": "26.3",
                                  "source-platform": "win", "source-build": "0.0.0 (0000.0.0.0)"})
    add(add(root, "document-format-change-manifest"), "ManifestByVersion")
    datasource(root)
    sheets = add(root, "worksheets")
    worksheet(sheets, SHEETS[0], "city", "Night CM per order", "Bar")
    worksheet(sheets, SHEETS[1], "hour", "CM per order", "Bar")
    worksheet(sheets, SHEETS[2], "orders", "week", "Line", "experiment_group")
    worksheet(sheets, SHEETS[3], "band", "On time rate", "Bar")
    dashboard(root)
    windows = add(root, "windows", **{"source-height": "30"})
    win = add(windows, "window", **{"class": "dashboard", "name": "Night Owl overview", "maximized": "true"})
    views = add(win, "viewpoints")
    for name in SHEETS:
        add(add(views, "viewpoint", name=name), "zoom", type="entire-view")
    add(win, "active", id="-1")
    preview = add(win, "device-preview")
    add(preview, "device", is_portrait="true", name="Generic Phone", type="Phone")
    for name in SHEETS:
        sheet_window = add(windows, "window", **{"class": "worksheet", "name": name})
        cards = add(sheet_window, "cards")
        left = add(cards, "edge", name="left")
        strip = add(left, "strip", size="160")
        for card in ["pages", "filters", "marks"]:
            add(strip, "card", type=card)
        top = add(cards, "edge", name="top")
        for card in ["columns", "rows", "title"]:
            add(add(top, "strip", size="2147483647"), "card", type=card)
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    output = ROOT / "dashboard" / "tableau" / "Zippto Night Owl.twbx"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as package:
        package.writestr("Zippto Night Owl.twb", xml)
        package.write(ROOT / "dashboard" / CSV_NAME, f"Data/{CSV_NAME}")
    print(f"Created {output}")


if __name__ == "__main__":
    main()

"""Generate the Power BI project powerbi/CDERCaseStudy.pbip (PBIP: TMDL semantic model + PBIR report), same layout as a
project saved by Power BI Desktop in developer mode. Star schema (facts: Production, Receivables, Deadlines, Clients, Staff,
Usage; dimensions: Date, Site, Segment, Service), measures in display folders, RLS role 'Site manager', 4 pages.
Power Query reads the clean CSV files of data/sim/ through the DataFolder parameter (Power Query has no relative paths:
set it to <your clone>\data\ once, in Transform data > Manage parameters). Run: python tools/build_pbip.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import FICT, FOOT  # noqa: E402

PBI = ROOT / "powerbi"
NS = uuid.UUID("3b8f4f0e-7d1a-4c1b-9a77-0c2e5d9a4f21")
DATA_FOLDER = r"C:\case-study-cder\data" + "\\"
BASE_THEME = PBI / "themes" / "Fluent2-CY26SU10.json"  # Power BI Desktop base theme (as saved by Desktop in PBIR projects)


def uid(*p: str) -> str:
    return str(uuid.uuid5(NS, "/".join(p)))


def q(name: str) -> str:
    return name if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) else "'" + name.replace("'", "''") + "'"


# ============================================================ TMDL
TYPES = {"date": "dateTime", "int": "int64", "num": "double", "text": "string", "bool": "boolean"}
M_TYPES = {"date": "type date", "int": "Int64.Type", "num": "type number", "text": "type text", "bool": "type logical"}


def tmdl_table(model: str, name: str, cols: list[tuple], source: str | None = None, measures: list[tuple] = (),
               calc_cols: list[tuple] = (), extra: str = "", data_category: str | None = None, hidden: bool = False) -> str:
    """cols: (name, kind, props dict); measures: (name, expr, fmt, folder, description); calc_cols: (name, expr, kind, props)."""
    t = [f"table {q(name)}", f"\tlineageTag: {uid(model, name)}"]
    if data_category:
        t.append(f"\tdataCategory: {data_category}")
    if hidden:
        t.append("\tisHidden")
    t.append("")
    for m_name, expr, fmt, folder, desc in measures:
        if desc:
            t.append(f"\t/// {desc}")
        t += [f"\tmeasure {q(m_name)} = {expr}"]
        if fmt:
            t.append(f"\t\tformatString: {fmt}")
        if folder:
            t.append(f"\t\tdisplayFolder: {folder}")
        t += [f"\t\tlineageTag: {uid(model, name, m_name)}", ""]

    def col_props(kind: str, p: dict) -> list[str]:
        out = [f"\t\tdataType: {TYPES[kind]}"]
        if p.get("hidden"):
            out.append("\t\tisHidden")
        if p.get("key"):
            out.append("\t\tisKey")
        if p.get("fmt") or kind == "date":
            out.append(f"\t\tformatString: {p.get('fmt', 'dd mmm yyyy')}")
        out.append(f"\t\tsummarizeBy: {p.get('summarize', 'none')}")
        return out

    for c_name, kind, p in cols:
        t += [f"\tcolumn {q(c_name)}"] + col_props(kind, p)[:1] + col_props(kind, p)[1:] + [
            f"\t\tlineageTag: {uid(model, name, c_name)}", f"\t\tsourceColumn: {c_name}"]
        if p.get("sort"):
            t.append(f"\t\tsortByColumn: {q(p['sort'])}")
        if kind == "date":
            t += ["", "\t\tannotation UnderlyingDateTimeDataType = Date"]
        t.append("")
    for c_name, expr, kind, p in calc_cols:
        t += [f"\tcolumn {q(c_name)} = {expr}"] + col_props(kind, p) + [f"\t\tlineageTag: {uid(model, name, c_name)}", ""]
    t.append(extra if extra else "")
    if source is not None:
        t += [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource ="]
        t += ["\t\t\t\t" + line for line in source.strip().splitlines()]
        t.append("")
    return "\n".join(t) + "\n"


def write_model(model: str, tables: dict[str, str], rels: list[dict], time_intel_auto: bool) -> None:
    sm = PBI / f"{model}.SemanticModel"
    if sm.exists():
        shutil.rmtree(sm)
    (sm / "definition" / "tables").mkdir(parents=True)
    (sm / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": model}, "config": {"version": "2.0", "logicalId": uid(model, "sm")}}, indent=2), encoding="utf-8")
    (sm / "definition.pbism").write_text(json.dumps({"version": "4.2", "settings": {}}, indent=2), encoding="utf-8")
    d = sm / "definition"
    (d / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1606\n", encoding="utf-8")
    order = json.dumps(list(tables) + ["DataFolder"])
    (d / "model.tmdl").write_text(
        "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n"
        + ("\tdiscourageImplicitMeasures\n" if not time_intel_auto else "")
        + "\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
        + "annotation __PBI_TimeIntelligenceEnabled = 0\n\n"
        + f"annotation PBI_QueryOrder = {order}\n\n" + "".join(f"ref table {q(t)}\n" for t in tables), encoding="utf-8")
    (d / "expressions.tmdl").write_text(
        f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        f"\tlineageTag: {uid(model, 'DataFolder')}\n\n\tannotation PBI_ResultType = Text\n", encoding="utf-8")
    for t, body in tables.items():
        (d / "tables" / f"{t}.tmdl").write_text(body, encoding="utf-8")
    rl = []
    for r in rels:
        rl.append(f"relationship {uid(model, r['from'], r['to'])}")
        if r.get("both"):
            rl.append("\tcrossFilteringBehavior: bothDirections")
        if r.get("m2m"):
            rl += ["\tfromCardinality: many", "\ttoCardinality: many"]
        rl += [f"\tfromColumn: {r['from']}", f"\ttoColumn: {r['to']}", ""]
    (d / "relationships.tmdl").write_text("\n".join(rl), encoding="utf-8")


# ============================================================ PBIR
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
LIT = lambda v: {"expr": {"Literal": {"Value": v}}}  # noqa: E731


def fld(ref: str) -> tuple[dict, str, str]:
    """'M:Measure' | 'Table.Column' | 'SUM:Table.Column' -> (field, queryRef, nativeQueryRef)."""
    if ref.startswith("M:"):
        m = ref[2:]
        return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": m}}, f"_Measures.{m}", m
    if ref.startswith("SUM:"):
        t, c = ref[4:].split(".", 1)
        return ({"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "Function": 0}},
                f"Sum({t}.{c})", f"Sum of {c}")
    t, c = ref.split(".", 1)
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, f"{t}.{c}", c


def visual(name: str, vtype: str, pos: tuple, roles: dict | None = None, title: str | None = None, objects: dict | None = None,
           text: list | None = None, filters: list | None = None, alt: str | None = None) -> dict:
    x, y, w, h = pos
    z = 1000 + len(name)
    v: dict = {"$schema": f"{SCHEMA}/visualContainer/2.4.0/schema.json", "name": name,
               "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": int(y * 10 + x)}, "visual": {"visualType": vtype}}
    if roles:
        qs = {}
        for role, refs in roles.items():
            pr = []
            for r in refs:
                label = None
                if "|" in r:
                    r, label = r.split("|", 1)
                f, qr, nq = fld(r)
                p = {"field": f, "queryRef": qr, "nativeQueryRef": nq}
                if label:
                    p["displayName"] = label
                pr.append(p)
            qs[role] = {"projections": pr}
        v["visual"]["query"] = {"queryState": qs}
        v["visual"]["drillFilterOtherVisuals"] = True
    if text is not None:  # textbox: list of (text, size_pt, color, bold)
        paras = [{"textRuns": [{"value": s, "textStyle": {"fontSize": f"{sz}pt", "color": col, **({"fontWeight": "bold"} if b else {})}}]}
                 for s, sz, col, b in text]
        v["visual"]["objects"] = {"general": [{"properties": {"paragraphs": paras}}]}
        v["visual"]["visualContainerObjects"] = {"background": [{"properties": {"show": LIT("false")}}],
                                                 "border": [{"properties": {"show": LIT("false")}}]}
        return v
    if objects:
        v["visual"]["objects"] = objects
    vco = {}
    if title is not None:
        vco["title"] = [{"properties": {"show": LIT("true"), "text": LIT("'" + title.replace("'", "''") + "'")}}]
    if alt:
        vco["general"] = [{"properties": {"altText": LIT("'" + alt.replace("'", "''") + "'")}}]
    if vco:
        v["visual"]["visualContainerObjects"] = vco
    if filters:
        v["filterConfig"] = {"filters": filters}
    return v


def year_filter(entity: str, column: str, year: int, fname: str = "yearFilter") -> dict:
    return {"name": fname, "type": "Categorical",
            "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": column}},
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": column}}],
                                                       "Values": [[{"Literal": {"Value": f"{year}L"}}]]}}}]}}


def write_report(model: str, theme_name: str | None, pages: list[dict]) -> None:
    rp = PBI / f"{model}.Report"
    if rp.exists():
        shutil.rmtree(rp)
    (rp / "definition" / "pages").mkdir(parents=True)
    (rp / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": model}, "config": {"version": "2.0", "logicalId": uid(model, "rp")}}, indent=2), encoding="utf-8")
    (rp / "definition.pbir").write_text(json.dumps({"version": "4.0", "datasetReference": {"byPath": {"path": f"../{model}.SemanticModel"}}}, indent=2), encoding="utf-8")
    d = rp / "definition"
    (d / "version.json").write_text(json.dumps({"$schema": f"{SCHEMA}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"}, indent=2), encoding="utf-8")
    imp = {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"}
    tc = {"baseTheme": {"name": "Fluent2-CY26SU10", "reportVersionAtImport": imp, "type": "SharedResources"}}
    pk = [{"name": "SharedResources", "type": "SharedResources",
           "items": [{"name": "Fluent2-CY26SU10", "path": "BaseThemes/Fluent2-CY26SU10.json", "type": "BaseTheme"}]}]
    (rp / "StaticResources" / "SharedResources" / "BaseThemes").mkdir(parents=True)
    shutil.copy(BASE_THEME, rp / "StaticResources" / "SharedResources" / "BaseThemes" / BASE_THEME.name)
    if theme_name:
        tc["customTheme"] = {"name": theme_name, "reportVersionAtImport": imp, "type": "RegisteredResources"}
        pk.append({"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": theme_name, "path": theme_name, "type": "CustomTheme"}]})
        (rp / "StaticResources" / "RegisteredResources").mkdir(parents=True)
        shutil.copy(PBI / "theme.json", rp / "StaticResources" / "RegisteredResources" / theme_name)
    (d / "report.json").write_text(json.dumps({
        "$schema": f"{SCHEMA}/report/3.3.0/schema.json", "themeCollection": tc, "resourcePackages": pk,
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}, indent=2), encoding="utf-8")
    ids = []
    for i, pg in enumerate(pages):
        pid = uid(model, "page", str(i)).replace("-", "")[:20]
        ids.append(pid)
        pd_ = d / "pages" / pid
        (pd_ / "visuals").mkdir(parents=True)
        pj = {"$schema": f"{SCHEMA}/page/2.1.0/schema.json", "name": pid, "displayName": pg["name"], "displayOption": "FitToPage",
              "height": 720, "width": 1280}
        if pg.get("filters"):
            pj["filterConfig"] = {"filters": pg["filters"]}
        (pd_ / "page.json").write_text(json.dumps(pj, indent=2, ensure_ascii=False), encoding="utf-8")
        for v in pg["visuals"]:
            (pd_ / "visuals" / v["name"]).mkdir()
            (pd_ / "visuals" / v["name"] / "visual.json").write_text(json.dumps(v, indent=2, ensure_ascii=False), encoding="utf-8")
    (d / "pages" / "pages.json").write_text(json.dumps({"$schema": f"{SCHEMA}/pagesMetadata/1.1.0/schema.json", "pageOrder": ids,
                                                        "activePageName": ids[0]}, indent=2), encoding="utf-8")
    (PBI / f"{model}.pbip").write_text(json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{model}.Report"}}],
                                                   "settings": {"enableAutoRecovery": True}}, indent=2), encoding="utf-8")



def m_csv(path: str, cols: list[tuple]) -> str:
    """Power Query: read a clean CSV from the DataFolder parameter and type its columns (en-US culture)."""
    typed = ", ".join(f'{{"{c}", {M_TYPES[k]}}}' for c, k, _ in cols)
    return "\n".join(["let", f'\tSource = Csv.Document(File.Contents(DataFolder & "{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
                      "\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
                      f'\tTyped = Table.TransformColumnTypes(Promoted, {{{typed}}}, "en-US")', "in", "\tTyped"])


def write_role(model: str) -> None:
    d = PBI / f"{model}.SemanticModel" / "definition"
    (d / "roles").mkdir(exist_ok=True)
    (d / "roles" / "Site manager.tmdl").write_text(
        "role 'Site manager'\n\tmodelPermission: read\n\n"
        "\t/// A site manager sees only the site mapped to their account in SiteAccess (fictional example.com accounts).\n"
        "\ttablePermission Site = Site[Site] = LOOKUPVALUE ( SiteAccess[Site], SiteAccess[UserPrincipalName], USERPRINCIPALNAME () )\n\n"
        f"\tannotation PBI_Id = {uid(model, 'role').replace('-', '')}\n", encoding="utf-8")
    mt = d / "model.tmdl"
    mt.write_text(mt.read_text(encoding="utf-8") + "ref role 'Site manager'\n", encoding="utf-8")


# ============================================================ model
SNAP = "VAR d = CALCULATE ( MAX ( {t}[MonthStart] ) )"
P3 = "DATESINPERIOD ( 'Date'[Date], EOMONTH ( d, 0 ), -3, MONTH )"
P12 = "DATESINPERIOD ( 'Date'[Date], EOMONTH ( d, 0 ), -12, MONTH )"
MEASURES = [
    # name, DAX, format, folder, description
    ("Billed fees", "SUM ( Production[Billed] )", "€#,0", "1 Fees", "Invoiced fees excl. VAT, by invoice date (progress invoices + December year-end balance invoices)."),
    ("Year-end invoices", "SUM ( Production[BilledYearEnd] )", "€#,0", "1 Fees", "December year-end fixed-fee balance invoices: seasonal, explains the December peak."),
    ("Billed fees R12", f"{SNAP.format(t='Production')} RETURN CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), {P12} )", "€#,0", "1 Fees",
     "Rolling 12 months ending with the last month in context: removes seasonality."),
    ("Billed fees R12 PY", f"{SNAP.format(t='Production')} RETURN CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), DATESINPERIOD ( 'Date'[Date], EOMONTH ( d, -12 ), -12, MONTH ) )",
     "€#,0", "1 Fees", "Same rolling 12 months, one year earlier."),
    ("Billed fees R12 YoY %", "DIVIDE ( [Billed fees R12] - [Billed fees R12 PY], [Billed fees R12 PY] )", "+0.0%;-0.0%;0.0%", "1 Fees", "Growth of the rolling 12 months: the headline growth figure."),
    ("Billed fees MoM %", f"{SNAP.format(t='Production')} VAR cur = CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d ) "
     "VAR prev = CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = EDATE ( d, -1 ) ) RETURN DIVIDE ( cur - prev, prev )",
     "+0.0%;-0.0%;0.0%", "1 Fees", "Last month vs previous month. Seasonal: never escalate on it alone."),
    ("Billed fees YoY %", f"{SNAP.format(t='Production')} VAR cur = CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d ) "
     "VAR py = CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = EDATE ( d, -12 ) ) RETURN DIVIDE ( cur - py, py )",
     "+0.0%;-0.0%;0.0%", "1 Fees", "Last month vs the same month last year."),
    ("Hours", "SUM ( Production[Hours] )", "#,0", "2 Production", "Hours recorded in the production tool (month closed on the 10th)."),
    ("Time value", "SUM ( Production[TimeValue] )", "€#,0", "2 Production", "Hours valued at standard hourly rates."),
    ("Billed time value", "SUM ( Production[BilledTimeValue] )", "€#,0", "2 Production", "Time value of the time covered by the invoices of the period."),
    ("Realisation %", "DIVIDE ( [Billed fees], [Billed time value] )", "0.0%", "2 Production",
     "Billed fees / time value of the billed time. Read by service line AND in total (mix effect)."),
    ("Unbilled WIP", f"{SNAP.format(t='Production')} RETURN CALCULATE ( SUM ( Production[WIP] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d )",
     "€#,0", "2 Production", "Time value recorded and not invoiced at the last month end in context."),
    ("WIP days", f"{SNAP.format(t='Production')} VAR wip = CALCULATE ( SUM ( Production[WIP] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d ) "
     f"VAR per = {P3} VAR tv = CALCULATE ( [Time value], REMOVEFILTERS ( 'Date' ), per ) RETURN DIVIDE ( wip, DIVIDE ( tv, COUNTROWS ( per ) ) )",
     "0.0", "2 Production", "Unbilled WIP / average daily time value of the last 3 months. Seasonal: compare with the firm or last year."),
    ("Open receivables", f"{SNAP.format(t='Receivables')} RETURN CALCULATE ( SUM ( Receivables[OpenAR] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d )",
     "€#,0", "3 Receivables", "Invoices not paid at the last month end in context."),
    ("Overdue receivables", f"{SNAP.format(t='Receivables')} RETURN CALCULATE ( SUM ( Receivables[OverdueAR] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d )",
     "€#,0", "3 Receivables", "Open invoices past their due date (30 days) at the last month end."),
    ("Overdue %", "DIVIDE ( [Overdue receivables], [Open receivables] )", "0.0%", "3 Receivables", "Share of open receivables that are overdue."),
    ("DSO", f"{SNAP.format(t='Receivables')} VAR ar = CALCULATE ( SUM ( Receivables[OpenAR] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d ) "
     f"VAR per = {P3} VAR b = CALCULATE ( [Billed fees], REMOVEFILTERS ( 'Date' ), per ) RETURN DIVIDE ( ar, b ) * COUNTROWS ( per )",
     "0.0", "3 Receivables", "Days sales outstanding = open receivables / billed fees of the last 3 months x days."),
    ("Deadlines due", "SUM ( Deadlines[Due] )", "#,0", "4 Deadlines", "Filing deadlines due in the period (simulated calendar)."),
    ("Deadlines on time", "SUM ( Deadlines[OnTime] )", "#,0", "4 Deadlines", "Deadlines completed on or before the due date."),
    ("On time %", "DIVIDE ( [Deadlines on time], [Deadlines due] )", "0.0%", "4 Deadlines", "Share of deadlines met on time."),
    ("Active clients", f"{SNAP.format(t='Clients')} RETURN CALCULATE ( SUM ( Clients[ActiveClients] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d )",
     "#,0", "5 Clients", "Clients with an active engagement at the last month end (one ID per client after mapping)."),
    ("Retention 12m %", f"{SNAP.format(t='Clients')} VAR lost = CALCULATE ( SUM ( Clients[LostClients] ), REMOVEFILTERS ( 'Date' ), {P12} ) "
     "VAR act0 = CALCULATE ( SUM ( Clients[ActiveClients] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = EDATE ( d, -12 ) ) RETURN 1 - DIVIDE ( lost, act0 )",
     "0.0%", "5 Clients", "1 - clients lost over 12 months / clients active 12 months earlier."),
    ("FTE", f"{SNAP.format(t='Staff')} RETURN CALCULATE ( SUM ( Staff[FTE] ), REMOVEFILTERS ( 'Date' ), 'Date'[MonthStart] = d )", "#,0.0", "6 People",
     "Full-time equivalents at the last month end (site level; role groups under 5 people are never shown)."),
    ("Hours per production FTE", "DIVIDE ( [Hours], SUM ( Staff[ProductionFTE] ) )", "#,0", "6 People", "Monthly hours recorded per production FTE (workload)."),
    ("Training hours per FTE", "DIVIDE ( SUM ( Staff[TrainingHours] ), DIVIDE ( SUM ( Staff[FTE] ), DISTINCTCOUNT ( Staff[MonthStart] ) ) )", "#,0.0", "6 People",
     "Training hours / average FTE of the period."),
    ("Payslips", "SUM ( Staff[Payslips] )", "#,0", "6 People", "Payslips processed for clients."),
    ("Adoption %", "DIVIDE ( SUM ( Usage[ActiveManagers] ), SUM ( Usage[Managers] ) )", "0%", "7 Adoption", "Share of manager-weeks with at least one report view (from launch)."),
    ("Report views", "SUM ( Usage[Views] )", "#,0", "7 Adoption", "Report views by managers."),
    ("Checks passed", "CALCULATE ( COUNTROWS ( Checks ), Checks[passed] = TRUE )", "#,0", "8 Quality", "Automated SQL tests passed (data/output/tests.csv)."),
    ("Checks total", "COUNTROWS ( Checks )", "#,0", "8 Quality", "Automated SQL tests run."),
]


def build() -> None:
    M = "CDERCaseStudy"
    c_date = [("Date", "date", {"key": True}), ("Year", "int", {}), ("MonthNumber", "int", {"hidden": True}), ("MonthShort", "text", {"sort": "MonthNumber"}),
              ("YearMonth", "text", {"sort": "YearMonthNumber"}), ("YearMonthNumber", "int", {"hidden": True}), ("MonthStart", "date", {}), ("Quarter", "text", {})]
    c_site = [("Site", "text", {}), ("Zone", "text", {}), ("Managers", "int", {"hidden": True})]
    c_seg = [("Segment", "text", {"sort": "SegmentOrder"}), ("SegmentOrder", "int", {"hidden": True})]
    c_svc = [("ServiceCode", "text", {"hidden": True}), ("Service", "text", {"sort": "ServiceOrder"}), ("ServiceOrder", "int", {"hidden": True})]
    h = {"hidden": True}
    c_prod = [("MonthStart", "date", h), ("Site", "text", h), ("Segment", "text", h), ("ServiceCode", "text", h), ("Hours", "num", h),
              ("TimeValue", "num", h), ("Billed", "num", h), ("BilledYearEnd", "num", h), ("BilledTimeValue", "num", h), ("WIP", "num", h)]
    c_ar = [("MonthStart", "date", h), ("Site", "text", h), ("Segment", "text", h), ("OpenAR", "num", h), ("OverdueAR", "num", h)]
    c_dl = [("MonthStart", "date", h), ("Site", "text", h), ("Segment", "text", h), ("DeadlineType", "text", {}), ("Due", "int", h), ("OnTime", "int", h)]
    c_cl = [("MonthStart", "date", h), ("Site", "text", h), ("Segment", "text", h), ("ActiveClients", "int", h), ("NewClients", "int", h), ("LostClients", "int", h)]
    c_st = [("MonthStart", "date", h), ("Site", "text", h), ("FTE", "num", h), ("Headcount", "int", h), ("Leavers", "int", h), ("ProductionFTE", "num", h),
            ("TrainingHours", "num", h), ("Payslips", "int", h)]
    c_us = [("WeekStart", "date", h), ("Site", "text", h), ("Report", "text", {}), ("Managers", "int", h), ("ActiveManagers", "int", h), ("Views", "int", h)]
    c_acc = [("UserPrincipalName", "text", {}), ("Site", "text", {})]
    c_chk = [("test", "text", {}), ("passed", "bool", {}), ("detail", "text", {})]
    tables = {
        "Date": tmdl_table(M, "Date", c_date, m_csv("sim\\Date.csv", c_date), data_category="Time"),
        "Site": tmdl_table(M, "Site", c_site, m_csv("sim\\Site.csv", c_site)),
        "Segment": tmdl_table(M, "Segment", c_seg, m_csv("sim\\Segment.csv", c_seg)),
        "Service": tmdl_table(M, "Service", c_svc, m_csv("sim\\Service.csv", c_svc)),
        "Production": tmdl_table(M, "Production", c_prod, m_csv("sim\\Production.csv", c_prod)),
        "Receivables": tmdl_table(M, "Receivables", c_ar, m_csv("sim\\Receivables.csv", c_ar)),
        "Deadlines": tmdl_table(M, "Deadlines", c_dl, m_csv("sim\\Deadlines.csv", c_dl)),
        "Clients": tmdl_table(M, "Clients", c_cl, m_csv("sim\\Clients.csv", c_cl)),
        "Staff": tmdl_table(M, "Staff", c_st, m_csv("sim\\Staff.csv", c_st)),
        "Usage": tmdl_table(M, "Usage", c_us, m_csv("sim\\Usage.csv", c_us)),
        "SiteAccess": tmdl_table(M, "SiteAccess", c_acc, m_csv("sim\\SiteAccess.csv", c_acc), hidden=True),
        "Checks": tmdl_table(M, "Checks", c_chk, m_csv("output\\tests.csv", c_chk)),
        "_Measures": tmdl_table(M, "_Measures", [("_", "text", {"hidden": True})], "#table(type table [_ = text], {})", measures=MEASURES),
    }
    rels = []
    for f, keys in [("Production", ["Site", "Segment", "ServiceCode"]), ("Receivables", ["Site", "Segment"]), ("Deadlines", ["Site", "Segment"]),
                    ("Clients", ["Site", "Segment"]), ("Staff", ["Site"])]:
        rels.append({"from": f"{f}.MonthStart", "to": "Date.Date"})
        for k in keys:
            rels.append({"from": f"{f}.{k}", "to": f"{ {'Site': 'Site', 'Segment': 'Segment', 'ServiceCode': 'Service'}[k]}.{k}"})
    rels += [{"from": "Usage.WeekStart", "to": "Date.Date"}, {"from": "Usage.Site", "to": "Site.Site"}]
    write_model(M, tables, rels, time_intel_auto=False)
    write_role(M)

    R = __import__("pandas").read_csv(ROOT / "data/output/reference_values.csv").set_index("kpi_id")["value"]
    INK, MUTED = "#0B0B0B", "#52514E"
    y26 = [year_filter("Date", "Year", 2026, "year2026")]

    def head(title: str, sub: str) -> list[dict]:
        return [visual("title", "textbox", (20, 8, 1000, 40), text=[(title, 17, INK, True)]),
                visual("subtitle", "textbox", (20, 46, 1000, 30), text=[(sub, 10, MUTED, False)]),
                visual("tag", "textbox", (1060, 12, 200, 34), text=[("SIMULATED DATA", 9, "#9A3B12", True)]),
                visual("footer", "textbox", (20, 688, 1240, 26), text=[(f"Simulated data for {FICT} (not CDER) · {FOOT}", 8, "#898781", False)])]

    def kpis(*items: tuple) -> list[dict]:
        """(measure, title) or (measure, title, visual filters). Snapshot measures use the last month with data by default."""
        w = (1040 - 12 * (len(items) - 1)) / len(items)
        return [visual(f"kpi{i}", "card", (20 + i * (w + 12), 84, w, 92), {"Values": [f"M:{it[0]}"]}, title=it[1],
                       objects={"labels": [{"properties": {"fontSize": LIT("22D"), "color": {"solid": {"color": LIT("'#0B0B0B'")}}}}],
                                "categoryLabels": [{"properties": {"show": LIT("false")}}]},
                       filters=it[2] if len(it) > 2 else None) for i, it in enumerate(items)]

    def slicers() -> list[dict]:
        return [visual("siteSlicer", "slicer", (1072, 84, 188, 44), {"Values": ["Site.Site"]}, title="Site"),
                visual("monthSlicer", "slicer", (1072, 132, 188, 44), {"Values": ["Date.YearMonth"]}, title="Month (snapshot)")]

    pages = [
        {"name": "1 · Executive", "visuals": head(
            f"Rolling-12-month fees {R['BILLED_R12_YOY_OCT26']*100:+.1f} %; the December 2025 jump ({R['BILLED_MOM_DEC25']*100:+.0f} % on November) was seasonal",
            "Cards = last month with data (October 2026) · growth read on a rolling 12 months · realisation read by service line AND in total") + kpis(
            ("Billed fees R12", "Fees, rolling 12 months"), ("Billed fees R12 YoY %", "Growth (rolling 12 m)"), ("WIP days", "WIP days"),
            ("DSO", "DSO (days)"), ("Retention 12m %", "Client retention 12 m")) + slicers() + [
            visual("trend", "lineChart", (20, 188, 620, 300), {"Category": ["Date.YearMonth"], "Y": ["M:Billed fees", "M:Year-end invoices"]},
                   title="Billed fees by month: December = year-end invoices, not growth", alt="Monthly billed fees with year-end invoices"),
            visual("byService", "clusteredBarChart", (652, 188, 608, 300), {"Category": ["Service.Service"], "Y": ["M:Realisation %"]},
                   title="Realisation % by service line (2026 year to date)", alt="Realisation by service line", filters=y26),
            visual("notes", "textbox", (20, 500, 1240, 180), text=[
                ("How to read this page (manager guide, docs/manager_guide.md)", 11, INK, True),
                ("Growth = rolling 12 months vs the 12 months before. A single month (December, spring) moves with the invoicing calendar.", 9.5, MUTED, False),
                ("Realisation can rise in total while it falls in every service line when the mix moves to payroll: always read both.", 9.5, MUTED, False),
                ("Month closed on the 10th: before that date, last month's hours are still about 8 % short.", 9.5, MUTED, False)]),
        ]},
        {"name": "2 · Site performance", "visuals": head(
            f"Site 07 holds {R['WIP_DAYS_S07_JUN26']:.0f} days of unbilled WIP in June 2026, about twice the firm: billing has fallen behind",
            "WIP days are seasonal: compare a site with the firm in the same month, or with itself a year earlier") + kpis(
            ("Unbilled WIP", "Unbilled WIP"), ("WIP days", "WIP days"), ("Realisation %", "Realisation 2026 YTD", y26), ("Hours per production FTE", "Hours / prod. FTE 2026", y26),
            ("Active clients", "Active clients")) + slicers() + [
            visual("wipSite", "clusteredBarChart", (20, 188, 620, 492), {"Category": ["Site.Site"], "Y": ["M:WIP days"]},
                   title="WIP days by site (snapshot month)", alt="WIP days by site"),
            visual("siteTable", "tableEx", (652, 188, 608, 492), {"Values": ["Site.Site", "Site.Zone", "M:Billed fees R12", "M:WIP days", "M:DSO", "M:On time %", "M:Retention 12m %"]},
                   title="Site scorecard", alt="Table of KPIs by site"),
        ]},
        {"name": "3 · Billing & receivables", "visuals": head(
            f"Winegrowing clients now pay later: DSO {R['DSO_WINE_OCT26']:.0f} days vs {R['DSO_OCT26']:.0f} for the firm (simulated)",
            "DSO = open receivables / billed fees of the last 3 months x days · overdue = past the 30-day due date") + kpis(
            ("Open receivables", "Open receivables"), ("Overdue %", "Overdue share"), ("DSO", "DSO (days)"), ("Billed fees MoM %", "Fees vs previous month"),
            ("Billed fees YoY %", "Fees vs same month last year")) + slicers() + [
            visual("dsoSeg", "clusteredBarChart", (20, 188, 620, 492), {"Category": ["Segment.Segment"], "Y": ["M:DSO"]}, title="DSO by client segment", alt="DSO by segment"),
            visual("arTrend", "lineChart", (652, 188, 608, 492), {"Category": ["Date.YearMonth"], "Y": ["M:Billed fees"], "Series": ["Segment.Segment"]},
                   title="Billed fees by month and segment", alt="Billed fees by month and segment"),
        ]},
        {"name": "4 · Deadlines & workload", "visuals": head(
            f"{R['ONTIME_YTD26']*100:.1f} % of 2026 deadlines met on time; the misses concentrate where WIP built up",
            "Simulated filing calendar (not a statement of legal deadlines) · workload = hours per production FTE · training per FTE") + kpis(
            ("On time %", "Deadlines on time 2026", y26), ("Deadlines due", "Deadlines due 2026", y26), ("Hours per production FTE", "Hours / prod. FTE 2026", y26),
            ("Training hours per FTE", "Training h / FTE 2026", y26), ("Adoption %", "Report adoption 2026", y26)) + slicers()[:1] + [
            visual("onTimeSite", "clusteredBarChart", (20, 188, 620, 492), {"Category": ["Site.Site"], "Y": ["M:On time %"]}, title="Deadlines on time by site (2026)",
                   alt="On-time rate by site", filters=y26),
            visual("adoption", "lineChart", (652, 188, 608, 492), {"Category": ["Date.YearMonth"], "Y": ["M:Adoption %"], "Series": ["Usage.Report"]},
                   title="Report adoption by month (share of manager-weeks with a view)", alt="Adoption by report"),
        ]},
    ]
    write_report(M, "CDERSteering.json", pages)


if __name__ == "__main__":
    build()
    n = sum(1 for _ in PBI.rglob("*") if _.is_file())
    print(f"powerbi/: {n} files (CDERCaseStudy.pbip: TMDL model, PBIR report, RLS role 'Site manager')")

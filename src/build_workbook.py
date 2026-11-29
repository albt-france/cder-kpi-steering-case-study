"""Excel pack for site managers: excel/site_kpi_pack.xlsx (SIMULATED data, fictional firm, not CDER).
Real formulas only (SUMIFS, XLOOKUP, IF), conditional formatting, one tab per zone, a Controls tab that recomputes firm
totals from the Data tab and compares them with the SQL reference values. Metadata emptied.
Run: python src/build_workbook.py
"""
from __future__ import annotations

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill

from common import FICT, FOOT, OUT, ROOT
from xlsx_kit import BOLD, WRAP, X, header, recalc, scrub_metadata

PATH = ROOT / "excel" / "site_kpi_pack.xlsx"
k = pd.read_csv(OUT / "kpi_site_month.csv", parse_dates=["month_start"])
k = k[k.site != "All sites"].copy()
sites = pd.read_csv(ROOT / "data/sim/Site.csv")
ref = pd.read_csv(OUT / "reference_values.csv").set_index("kpi_id")["value"]
RED, AMBER, GREEN = PatternFill("solid", fgColor="FBE3E3"), PatternFill("solid", fgColor="FFF1D6"), PatternFill("solid", fgColor="E1F4EC")

wb = Workbook()
ws = wb.active
ws.title = "README"
for r in [["Site KPI pack (SIMULATED DATA)"], [f"Simulated data for {FICT}. Not CDER data."],
          ["Change the snapshot month in Controls!B3 (first day of a month, Jan 2025 - Oct 2026): every zone tab recalculates."],
          ["Data = one row per site and month, exported from the SQL pipeline (data/output/kpi_site_month.csv)."],
          ["Zone tabs = SUMIFS on Data; Controls = firm totals recomputed with formulas vs SQL reference values."],
          ["Definitions: docs/kpi_dictionary.md. WIP days and DSO use the last 3 months; R12 = rolling 12 months."], [FOOT]]:
    ws.append(r)
ws["A1"].font = Font(bold=True, size=14)
ws.column_dimensions["A"].width = 120

# Sites lookup table
st = wb.create_sheet("Sites")
header(st, ["Site", "Zone", "Managers"], [12, 10, 10])
for r in sites.itertuples(index=False):
    st.append([r.Site, r.Zone, r.Managers])

# Data
d = wb.create_sheet("Data")
cols = ["Site", "Month", "Days", "Billed", "TimeValue", "BilledTimeValue", "WIP", "OpenAR", "OverdueAR", "Due", "OnTime", "Hours"]
header(d, cols, [10, 12, 6, 14, 14, 14, 14, 14, 14, 8, 8, 12])
for r in k.sort_values(["site", "month_start"]).itertuples(index=False):
    d.append([r.site, r.month_start.to_pydatetime(), int(r.days), round(r.billed, 2), round(r.time_value, 2), round(r.billed_tv, 2),
              round(r.wip, 2), round(r.open_ar, 2), round(r.overdue_ar, 2), int(r.due), int(r.on_time), round(r.hours, 2)])
n = d.max_row
for row in d.iter_rows(min_row=2, min_col=2, max_col=2):
    for c in row:
        c.number_format = "yyyy-mm"
rng = {c: f"Data!${chr(65 + i)}$2:${chr(65 + i)}${n}" for i, c in enumerate(cols)}


def sumifs(col: str, site_ref: str | None, start: str, end: str) -> str:
    crit = f'{rng["Site"]},{site_ref},' if site_ref else ""
    return f'SUMIFS({rng[col]},{crit}{rng["Month"]},">="&{start},{rng["Month"]},"<="&{end})'


# Controls (snapshot month + firm totals vs SQL)
ct = wb.create_sheet("Controls")
ct.column_dimensions["A"].width = 46
for c in "BCDE":
    ct.column_dimensions[c].width = 18
ct["A1"] = "Controls: firm totals recomputed with formulas vs SQL reference values (SIMULATED DATA)"
ct["A1"].font = Font(bold=True, size=12)
ct["A3"], ct["B3"] = "Snapshot month (first day)", pd.Timestamp("2026-10-01").to_pydatetime()
ct["B3"].number_format = "yyyy-mm-dd"
ct["A4"], ct["B4"] = "Start of the 3-month window", "=EDATE(B3,-2)"
ct["A5"], ct["B5"] = "Start of the 12-month window", "=EDATE(B3,-11)"
for c in ("B4", "B5"):
    ct[c].number_format = "yyyy-mm-dd"
ct.append([])
ct.append(["Check", "Formula (Data tab)", "SQL reference", "Difference", "Status"])
for c in ct[7]:
    c.font = BOLD
y0, y1 = "DATE(2025,1,1)", "DATE(2025,12,1)"
o = "DATE(2026,10,1)"
checks = [
    ("Billed fees, year 2025", f"={sumifs('Billed', None, y0, y1)}", ref["BILLED_2025"]),
    ("Hours, year 2025", f"={sumifs('Hours', None, y0, y1)}", ref["HOURS_2025"]),
    ("Realisation %, year 2025", f"={sumifs('Billed', None, y0, y1)}/{sumifs('BilledTimeValue', None, y0, y1)}", ref["REAL_2025"]),
    ("Billed fees R12, Oct 2026", f"={sumifs('Billed', None, 'DATE(2025,11,1)', o)}", ref["BILLED_R12_OCT26"]),
    ("Unbilled WIP, Oct 2026", f"={sumifs('WIP', None, o, o)}", ref["WIP_OCT26"]),
    ("WIP days, Oct 2026", f"={sumifs('WIP', None, o, o)}/({sumifs('TimeValue', None, 'DATE(2026,8,1)', o)}/92)", ref["WIP_DAYS_OCT26"]),
    ("Open receivables, Oct 2026", f"={sumifs('OpenAR', None, o, o)}", ref["AR_OCT26"]),
    ("DSO, Oct 2026", f"={sumifs('OpenAR', None, o, o)}/{sumifs('Billed', None, 'DATE(2026,8,1)', o)}*92", ref["DSO_OCT26"]),
    ("WIP days, Site 07, Jun 2026", f'={sumifs("WIP", chr(34) + "Site 07" + chr(34), "DATE(2026,6,1)", "DATE(2026,6,1)")}/'
                                     f'({sumifs("TimeValue", chr(34) + "Site 07" + chr(34), "DATE(2026,4,1)", "DATE(2026,6,1)")}/91)', ref["WIP_DAYS_S07_JUN26"]),
]
for i, (lab, f, v) in enumerate(checks, start=8):
    ct.append([lab, f, float(v), f"=B{i}-C{i}", f'=IF(ABS(D{i})<=IF(ABS(C{i})>10,0.01,0.000001),"OK","CHECK")'])
    fmt = "0.0%" if "%" in lab else "#,##0.0" if "days" in lab or "DSO" in lab else "#,##0.00"
    for c in ("B", "C", "D"):
        ct[f"{c}{i}"].number_format = fmt
last = 7 + len(checks)
ct.conditional_formatting.add(f"E8:E{last}", CellIsRule(operator="equal", formula=['"OK"'], fill=GREEN))
ct.conditional_formatting.add(f"E8:E{last}", CellIsRule(operator="equal", formula=['"CHECK"'], fill=RED))
ct.append([])
ct.append([FOOT])

# one tab per zone
for zone in ["Zone A", "Zone B", "Zone C", "Zone D"]:
    z = wb.create_sheet(zone)
    z["A1"] = f"{zone}: site KPIs at the snapshot month (Controls!B3) · SIMULATED DATA"
    z["A1"].font = Font(bold=True, size=12)
    hdr = ["Site", "Zone (lookup)", "Billed fees R12", "Realisation R12", "Unbilled WIP", "WIP days", "Open receivables", "DSO (days)",
           "Overdue %", "Deadlines on time R12"]
    z.append([])
    z.append(hdr)
    for c in z[3]:
        c.font, c.alignment = BOLD, WRAP
    for i, w in enumerate([10, 12, 16, 14, 15, 10, 16, 10, 10, 14], 1):
        z.column_dimensions[chr(64 + i)].width = w
    S, S3, S12 = "Controls!$B$3", "Controls!$B$4", "Controls!$B$5"
    days3 = f"SUMIFS({rng['Days']},{rng['Site']},$A{{r}},{rng['Month']},\">=\"&{S3},{rng['Month']},\"<=\"&{S})"
    for j, site in enumerate(sites[sites.Zone == zone].Site, start=4):
        r = j
        z.append([site, f"={X}(A{r},Sites!$A$2:$A$20,Sites!$B$2:$B$20)",
                  f"={sumifs('Billed', f'$A{r}', S12, S)}",
                  f"={sumifs('Billed', f'$A{r}', S12, S)}/{sumifs('BilledTimeValue', f'$A{r}', S12, S)}",
                  f"={sumifs('WIP', f'$A{r}', S, S)}",
                  f"=E{r}/({sumifs('TimeValue', f'$A{r}', S3, S)}/{days3.format(r=r)})",
                  f"={sumifs('OpenAR', f'$A{r}', S, S)}",
                  f"=G{r}/{sumifs('Billed', f'$A{r}', S3, S)}*{days3.format(r=r)}",
                  f"={sumifs('OverdueAR', f'$A{r}', S, S)}/G{r}",
                  f"={sumifs('OnTime', f'$A{r}', S12, S)}/{sumifs('Due', f'$A{r}', S12, S)}"])
        for c, fmt in zip("CDEFGHIJ", ["#,##0", "0.0%", "#,##0", "0.0", "#,##0", "0.0", "0.0%", "0.0%"]):
            z[f"{c}{r}"].number_format = fmt
    end = z.max_row
    z.conditional_formatting.add(f"F4:F{end}", CellIsRule(operator="greaterThan", formula=["35"], fill=RED))
    z.conditional_formatting.add(f"H4:H{end}", CellIsRule(operator="greaterThan", formula=["45"], fill=RED))
    z.conditional_formatting.add(f"D4:D{end}", CellIsRule(operator="lessThan", formula=["0.85"], fill=AMBER))
    z.conditional_formatting.add(f"J4:J{end}", CellIsRule(operator="lessThan", formula=["0.9"], fill=AMBER))
    z.append([])
    z.append(["Red: WIP days > 35 or DSO > 45 · amber: realisation < 85 % or deadlines on time < 90 % (thresholds: docs/kpi_dictionary.md)"])
    z.append([FOOT])
    z.freeze_panes = "B4"

wb._sheets = [wb[n] for n in ["README", "Controls", "Zone A", "Zone B", "Zone C", "Zone D", "Data", "Sites"]]
wb.properties.creator = ""
wb.properties.lastModifiedBy = ""
PATH.parent.mkdir(parents=True, exist_ok=True)
wb.save(PATH)
how = recalc(PATH)
scrub_metadata(PATH)
print(f"written excel/site_kpi_pack.xlsx (recalculated by: {how})")

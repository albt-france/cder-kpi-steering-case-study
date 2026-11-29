"""Build site/report/cder_kpi_steering_case_study.pdf: 7 pages (0 to 6), 1600 x 900, grey-beige background, white cards,
title = conclusion, PUBLIC DATA / SIMULATED tag on every visual, Segoe UI, rendered by Edge headless (pdf_kit).
The build fails if a card overflows or the page count is not 7. Run: python src/build_pdf.py
"""
from __future__ import annotations

import pandas as pd

import charts
import pdf_kit
from common import ACCESSED, AI, FICT, OUT, TITLE, key_numbers
from content import AI_CASES, CDER_FACTS, GUARDRAILS, INVENTORY, KPIS, MISSIONS, OFFER, ROADMAP, SIRENE_FACTS, SOURCES
from pdf_kit import card, page, render, table, tile

pdf_kit.CSS += """
figure svg { width: 100%; height: 100%; flex: 1; min-height: 0; }
.fig figure { overflow: hidden; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; flex: 1; min-height: 0; }
.grid-1-2 { display: grid; grid-template-columns: 1fr 2fr; gap: 12px; flex: 1; min-height: 0; }
.grid-2-1-1 { display: grid; grid-template-columns: 1.3fr 1fr 1fr; gap: 12px; flex: 1; min-height: 0; }
.row { flex: 1; min-height: 0; }
.star { display: grid; grid-template-columns: 1fr 1.2fr 1fr; grid-template-rows: repeat(4, 1fr); gap: 8px; height: calc(100% - 30px); }
.box { border: 1px solid #C9DDF5; background: #F3F8FE; border-radius: 6px; padding: 5px 8px; font-size: 12px; display: flex; flex-direction: column; justify-content: center; }
.box b { font-size: 12.5px; } .box.fact { background: #FFFFFF; border-color: #A3A19A; } .box.sec { background: #FBE9E0; border-color: #EB6834; }
.mission { font-size: 12.5px !important; } td.ok { color: #0E7A52; font-weight: 700; }
"""
K = key_numbers()
CH = charts.build_all()
REF = pd.read_csv(OUT / "validation.csv")
SIMT, PUBT = "SIMULATED", "PUBLIC DATA"
SRC_SIM = f"Simulated data for {FICT}, not CDER (seed 42)"


def fig(key: str, title: str, tag: str, cap: str = "", cls: str = "") -> str:
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return card(f"<h2>{title}</h2><figure>{CH[key]}</figure>{c}", f"fig {cls}", tag)


pages = []
# ---------------------------------------------------------------- 0 overview
pages.append(page(0, "Fix the exports, define the KPIs, then steer: on a simulated firm of CDER's scale this plan finds 8 of 8 planted issues and rejects a false alarm",
    f"A first-year data plan for the new Data Analyst role at CDER (offer of 17 Nov 2026). Real part: CDER's published facts and public data. Simulated part: {FICT}.",
    ["OVERVIEW"], f"""<div class="grid4">
{tile("PLANTED ISSUES FOUND", K["events"], "incl. the December 'growth' classified not escalated", SIMT)}
{tile("VALUES PROVEN TWICE", K["validation"], f"SQL reference = model tables (pandas); {K['tests']} SQL checks pass", SIMT)}
{tile("WIP DAYS, SITE 07", K["wip_s07_oct26"], f"vs {K['wip_firm_oct26']} for the firm in Oct 2026: about {K['wip_excess']} of time not invoiced", SIMT)}
{tile("DSO, WINEGROWING", K["dso_wine_oct26"], f"vs {K['dso_firm_oct26']} for the firm ({K['dso_wine_delta']} in a year)", SIMT)}
</div>
<div class="grid-2-1-1 p0">
{card('''<h2>Five questions a first data analyst must answer</h2><ol class="qs">
<li>Which data do the business teams already produce, and can it be trusted? (M1)</li>
<li>Which 15 KPIs steer the firm, with one definition and one owner each? (M2)</li>
<li>Can one Power BI model serve the direction, the CFO office and 19 sites? (M3)</li>
<li>Which levers really move performance, and which alarms are false? (M4)</li>
<li>How do managers adopt the indicators, and where can data and AI help next? (M5-M7)</li></ol>''')}
{card(f'''<h2>Three recommendations for the direction and the CFO</h2><ol class="reco">
<li><b>Fix identities and the month close first:</b> {K["dup_clients"]} clients had two IDs after a database merge; close the month on the 10th ({K["late_entry"]} of hours missing on the 5th).</li>
<li><b>Steer on rolling 12 months and peer comparison:</b> December {K["dec_mom"]} was seasonal (YoY {K["dec_yoy"]}); WIP is judged against the firm, not last month.</li>
<li><b>Act on three levers:</b> billing backlog at Site 07, the missing fee indexation ({K["idx_gap"]} a year) and Winegrowing payment delays ({K["wine_cash"]} of cash).</li></ol>''')}
{card(f'''<h2>Method</h2><ul class="small">
<li>Public data: job offer, cder.fr agency sitemap, SIRENE counts, INSEE, Eurostat (read {ACCESSED}).</li>
<li>Simulated firm: 19 sites, ~700 staff, ~8,000 clients, Jan 2024 - Oct 2026, messy exports of 3 tools, 8 hidden events.</li>
<li>DuckDB SQL with tests, a second implementation in pandas, Power BI project in TMDL/PBIR with RLS, Excel pack with live formulas.</li>
<li>No CDER internal data is used or guessed.</li></ul>''')}
</div>""", "Sources: CDER job offer (17 Nov 2026), cder.fr, SIRENE, INSEE, Eurostat · simulated firm data"))

# ---------------------------------------------------------------- 1 CDER and the job
facts = "".join(f"<li>{f}</li>" for f in CDER_FACTS)
miss = "".join(f"<tr><td><b>{m}</b></td><td class='mission'>{t}</td><td>{p}</td></tr>" for m, t, p in MISSIONS)
pages.append(page(1, f"CDER serves a rural, multi-department territory: {K['agencies_marne']} of its 19 agencies are in the Marne, where {K['crea_marne_2025']} businesses were created in 2025",
    "Public facts only. CDER figures are quoted as stated by CDER; SIRENE, INSEE and Eurostat figures are context, with no cause attributed to their changes.",
    ["PUBLIC DATA"], f"""<div class="grid-2 auto" style="flex:0 0 300px">
{card(f'''<h2>CDER, as published</h2><ul class="facts">{facts}<li>Sectors served (cder.fr): farmers and breeders, winegrowers, craftspeople, retailers, liberal professions, business creators</li>
<li>{SIRENE_FACTS}</li></ul><p class="note">Offer: <a href="{OFFER}">CDER careers portal</a>, Data Analyst, published 17 Nov 2026, read {ACCESSED}. A new role ("création de poste"), with the direction, the CFO office and every business team.</p>''', tag=PUBT)}
{card(f'''<h2>The seven missions of the offer, and where this study answers them</h2><table class="small">{miss}</table>''', tag=PUBT)}
</div>
<div class="grid4 fill">
{fig("agencies", "19 agencies over 6 departments", PUBT)}
{fig("density", f"{K['units_6dept']} active accounting units in the 6 departments", PUBT, f"SIRENE counts of legal units with an active 69.20Z establishment (Grand Est region: {K['units_r44']})")}
{fig("creations", f"{K['crea_6dept_2025']} business creations in 2025 (6 departments)", PUBT, "INSEE: all legal forms, incl. micro-entrepreneurs")}
{fig("eurostat", "French accounting market (M69.2), 2021-2024", PUBT, f"Enterprises {K['eu_ent']}; persons employed {K['eu_emp']}; turnover {K['eu_turn']}")}
</div>""", f"Sources: CDER job offer and cder.fr agency sitemap (read {ACCESSED}) · SIRENE (Licence Ouverte) · INSEE Melodi (Licence Ouverte) · Eurostat SBS (CC BY 4.0)"))

# ---------------------------------------------------------------- 2 data foundation & KPI design
inv = table(["Source", "Owner (role)", "Refresh", "Issue found", "Power Query access"],
            [[f"<b>{a}</b>", c, d, f, g] for a, b, c, d, e, f, g in [INVENTORY[i] for i in (0, 1, 3, 4, 5, 6)]])
kp = table(["KPI", "Definition", "Threshold", "Trap"], [[f"<b>{a}</b>", b, g, h] for a, b, c, d, e, f, g, h in [KPIS[i] for i in (1, 3, 5, 8, 9, 11)]])
pages.append(page(2, f"Before any dashboard: 9 sources inventoried, {K['dup_clients']} duplicated client IDs mapped, a month closed on the 10th and 15 KPIs defined once",
    "M1 identify, collect and structure · M2 design the steering KPIs. Every rule is in SQL (sql/01-03) and checked on each refresh (sql/99_tests.sql).",
    ["SIMULATED"], f"""<div class="grid-2-1-1 row" style="flex:1.45; grid-template-columns: 1.7fr 1fr 1fr">
{card(f"<h2>Data inventory (M1): owners are roles, never names</h2>{inv}", tag=SIMT)}
{fig("duplicates", f"{K['dup_clients']} clients under two IDs after a database merge", SIMT, "Without the mapping, their time is never matched to an invoice: WIP and client counts inflate")}
{fig("month_close", "Late time entries: close the month on the 10th", SIMT, f"{K['late_entry']} of last month's hours are still missing on the 5th")}
</div>
<div class="grid-1-2 row">
{card(f'''<h2>Quality checks ({K["tests"]} pass)</h2><ul class="small">
<li><b>Keys:</b> unique invoices and clients; one progress invoice per time record; every service label and site code standardised.</li>
<li><b>No double counting:</b> mapping one-to-one; no production ID outside the client master after mapping.</li>
<li><b>Totals:</b> fees in the model = sum of invoice lines; hours in the model = hours in the exports.</li>
<li><b>HR rule:</b> no published group under 5 people.</li>
<li><b>Bounds:</b> realisation, DSO, WIP days, on-time rates within plausible ranges.</li>
<li><b>Signals:</b> the December peak is classified not escalated.</li></ul>''', tag=SIMT)}
{card(f"<h2>KPI dictionary (M2), extract: 6 of 15 (docs/kpi_dictionary.md)</h2>{kp}", tag=SIMT)}
</div>""", f"{SRC_SIM} · docs/data_inventory.md, docs/data_issues_log.md, docs/kpi_dictionary.md"))

# ---------------------------------------------------------------- 3 Power BI steering
star = """<div class="star">
<div class="box"><b>Date</b>daily, marked date table</div><div class="box fact"><b>Production</b>hours, time value, fees, billed time, WIP</div><div class="box"><b>Site</b>19 sites, 4 zones</div>
<div class="box"><b>Segment</b>5 client segments</div><div class="box fact"><b>Receivables</b>open and overdue at month end</div><div class="box"><b>Service</b>5 service lines</div>
<div class="box sec"><b>SiteAccess</b>RLS 'Site manager' (USERPRINCIPALNAME)</div><div class="box fact"><b>Deadlines · Clients</b>due / on time · active / new / lost</div><div class="box"><b>_Measures</b>31 DAX measures in 8 folders</div>
<div class="box"><b>Checks</b>SQL tests, refreshed</div><div class="box fact"><b>Staff · Usage</b>site-level HR (>= 5) · report views</div><div class="box"><b>DataFolder</b>Power Query parameter</div>
</div>"""
vr = REF.iloc[[0, 3, 6, 10, 11, 13, 16, 17, 23]]
val = table(["Measure", "Context", "SQL", "Model tables", ""],
            [[r.measure, r.context, f"{r.sql:,.4f}" if abs(r.sql) < 10 else f"{r.sql:,.0f}", f"{r.pandas:,.4f}" if abs(r.pandas) < 10 else f"{r.pandas:,.0f}",
              "<span class='st st-pass'>MATCH</span>" if r.match else "<span class='st st-fail'>DIFF</span>"] for r in vr.itertuples()])
pages.append(page(3, f"One certified Power BI model for the direction, the CFO office and 19 sites: star schema, 31 documented measures, row-level security, {K['validation']} values proven",
    "M3 Power BI. powerbi/CDERCaseStudy.pbip is generated as TMDL + PBIR (reviewable in Git); Power Query reads the clean CSV files through one DataFolder parameter.",
    ["SIMULATED"], f"""<div class="grid-2 row" style="flex:1.25">
{card(f"<h2>Star schema (6 facts, 4 dimensions)</h2>{star}", tag=SIMT)}
{card(f'''<h2>Four pages, one question each</h2><table class="small">
<tr><th>Page</th><th>Question for the reader</th><th>Key measures</th></tr>
<tr><td><b>Executive</b></td><td>Are we growing, and is the month normal for the season?</td><td>Fees R12, R12 YoY, realisation by line, WIP days, DSO, retention</td></tr>
<tr><td><b>Site performance</b></td><td>Which site needs help this month, compared with the firm?</td><td>WIP days by site, site scorecard</td></tr>
<tr><td><b>Billing & receivables</b></td><td>Who pays late, and what cash is tied up?</td><td>Open and overdue receivables, DSO by segment</td></tr>
<tr><td><b>Deadlines & workload</b></td><td>Will we meet the filing calendar with the team we have?</td><td>On time %, hours per production FTE, training, adoption</td></tr></table>
<p class="small"><b>RLS 'Site manager':</b> the Site table is filtered with LOOKUPVALUE(SiteAccess[Site], SiteAccess[UserPrincipalName], USERPRINCIPALNAME()), so each manager sees only their site (fictional example.com accounts).</p>
<p class="small"><b>Excel pack</b> (excel/site_kpi_pack.xlsx): one tab per zone with SUMIFS / XLOOKUP formulas and a Controls tab: 9 / 9 totals equal the SQL values.</p>''', tag=SIMT)}
</div>
<div class="grid-1-2 row">
{card('''<h2>How the numbers are proven</h2><ol class="small">
<li>SQL computes every KPI (sql/04) and writes reference values.</li>
<li>pandas recomputes them from the exact tables Power BI loads, with the DAX logic (DATESINPERIOD windows, month-end snapshots).</li>
<li>tests/dax_validation.dax holds the same queries for the DAX query view of Power BI Desktop.</li>
<li>Honest limit: the project was generated and validated as files; it was not opened in Power BI Desktop for this study.</li></ol>''', tag=SIMT)}
{card(f"<h2>Validation extract ({K['validation']} match)</h2>{val}", tag=SIMT)}
</div>""", f"{SRC_SIM} · powerbi/, tests/dax_validation.dax, data/output/validation.csv"))

# ---------------------------------------------------------------- 4 performance levers
lev = table(["Lever", "Evidence", "Value at stake", "Action"], [
    ["<b>Billing backlog, Site 07</b>", f"WIP {K['wip_s07_jun26']} in Jun 2026 vs {K['wip_firm_jun26']} for the firm ({K['wip_s07_jun25']} in Jun 2025)", f"{K['wip_excess']} not invoiced", "Replace or lend capacity; weekly billing run"],
    ["<b>Fee indexation</b>", "Farming fees 2026 = 2025 at Sites 03, 06, 11, 14", f"{K['idx_gap']} a year ({K['idx_engagements']} engagements)", "Apply at renewal; add the check to the January routine"],
    ["<b>Payment delays</b>", f"Winegrowing DSO {K['dso_wine_oct26']} ({K['dso_wine_delta']})", f"{K['wine_cash']} of cash", "Reminder calendar by segment; review payment terms"],
    ["<b>Mix, not efficiency</b>", f"Total realisation {K['simpson_total']}, every line {K['simpson_lines']}", "avoid a false success story", "Report realisation by line first"],
])
pages.append(page(4, f"Three real levers (Site 07 billing backlog, missing fee indexation, Winegrowing payment delays) and two traps: a seasonal December and a mix effect",
    "M4 analyse and surface levers. Every signal is triaged by a written rule (sql/05_drivers.sql, out_signals) before it reaches a manager.",
    ["SIMULATED"], f"""<div class="grid-2 row">
{fig("wip", f"Site 07: WIP days doubled after 3 departures ({K['wip_s07_mar26']} in March, {K['wip_s07_oct26']} in October)", SIMT, "Compared with the firm in the same month: WIP is seasonal")}
{fig("simpson", f"Realisation up {K['simpson_total']} in total, down in every service line", SIMT, f"Payroll (realisation above 100 %) grew from {K['pay_share']} of billed time: a mix effect (Simpson's paradox)")}
</div>
<div class="grid-2-1-1 row">
{card(f"<h2>Levers and value at stake</h2>{lev}", tag=SIMT)}
{fig("december", "December: a peak, not growth", SIMT)}
{fig("dso", "Winegrowing clients pay later (simulated)", SIMT, "From November 2025; no link with any real event")}
</div>""", f"{SRC_SIM} · data/output/signals.csv, simpson.csv, wip_site.csv, dso_segment.csv"))

# ---------------------------------------------------------------- 5 adoption, data value, AI
rm = table(["When", "Phase", "Deliverables", "Success criteria"], [[f"<b>{a}</b>", b, c, d] for a, b, c, d in ROADMAP])
ai = table(["Use case", "Value", "Feas.", "Risk", "Approach (no LLM in this study)"], [[f"<b>{a}</b>", b, c, d, f] for a, b, c, d, e, f in AI_CASES])
pages.append(page(5, f"Adoption is earned, not launched: one coaching session took Zone C from {K['adopt_pre']} to {K['adopt_post']} of managers opening their report each week",
    "M5 help managers read the indicators · M6 create value from data (12-month plan) · M7 new uses of data and AI (scored backlog, guardrails, a leak caught).",
    ["SIMULATED"], f"""<div class="grid-2 row">
{fig("adoption", f"'Site performance' report: weekly views {K['views_ratio']} in Zone C after coaching", SIMT, "Manager guide: read in 5 minutes, 3 questions, what a gap does and does not mean (docs/manager_guide.md)")}
{card(f"<h2>12-month data value plan (M6)</h2>{rm}", tag=SIMT)}
</div>
<div class="grid-2-1-1 row" style="flex:1.25; grid-template-columns: 1.6fr 0.9fr 1fr">
{card(f"<h2>Data and AI backlog (M7), scored 1-5</h2>{ai}", tag=SIMT)}
{fig("leakage", "A churn score that looked perfect", SIMT, f"termination_reason is filled after a client leaves: AUC {K['auc_leak']} is leakage; honest score {K['auc_clean']}")}
{card("<h2>Guardrails</h2><ul class='small'>" + "".join(f"<li>{g}</li>" for g in GUARDRAILS) + "</ul>", tag=SIMT)}
</div>""", f"{SRC_SIM} · docs/manager_guide.md, docs/data_value_plan.md, docs/ai_use_cases.md"))

# ---------------------------------------------------------------- 6 methods, limits, AI note
src = table(["Source", "Use and licence", "Date"], [[f"<b>{a}</b>", c, d] for a, b, c, d in SOURCES])
pages.append(page(6, "Methods, limits and how to re-run: public facts are sourced and dated, simulated numbers are labelled and never presented as CDER's",
    "Everything re-runs with one command (python run_all.py). Collection is polite: neutral User-Agent, at most 1 request per second, no blocked site retried.",
    ["PUBLIC DATA", "SIMULATED"], f"""<div class="grid-2 row p6">
{card(f"<h2>Public sources</h2>{src}<p class='note'>CDER figures are quoted as stated by CDER in its job offer of 17 Nov 2026. SIRENE: counts of legal units only, no names, no officers, no rows stored.</p>", tag=PUBT)}
{card(f'''<h2>Method</h2><ol>
<li>Collect public data (src/collect_public.py), cache and log every HTTP code.</li>
<li>Simulate {FICT}: messy exports of 3 tools, 8 hidden events, seed 42 (src/simulate_firm.py).</li>
<li>Land the raw files as text, clean and model in DuckDB SQL, {K["tests"]} tests (sql/).</li>
<li>Second implementation in pandas: {K["validation"]} reference values; 8 / 8 events found from the outputs (src/compare_truth.py).</li>
<li>Generate the Power BI project (TMDL/PBIR, RLS), the Excel pack, the dashboard, this report and the notebook.</li></ol>
<p><b>AI note.</b> {AI}</p>''', tag=SIMT)}
</div>
<div class="grid-2 auto" style="flex:0 0 250px">
{card('''<h2>Limits</h2><ul class="small">
<li>No CDER internal data: the firm in pages 2-5 is fictional; its size is calibrated on CDER's published figures, its productivity on Eurostat (order of magnitude).</li>
<li>Deadlines follow a simulated calendar: nothing here is tax, legal or social advice.</li>
<li>The Power BI project was validated as files (model tables + DAX queries), not opened in Power BI Desktop.</li>
<li>Public changes (business creations, market growth) are shown without any cause attributed.</li></ul>''', tag=PUBT)}
{card('''<h2>Re-run</h2><ol class="small"><li>pip install -r requirements.txt</li><li>python run_all.py (collects only what is missing, then rebuilds everything)</li>
<li>Power BI Desktop: open powerbi/CDERCaseStudy.pbip, set DataFolder to &lt;clone&gt;&#92;data&#92;, refresh, run tests/dax_validation.dax</li></ol>''', tag=SIMT)}
</div>""", "Sources: see table · simulated data generated by src/simulate_firm.py"))

render(pages, TITLE, expected_pages=7)

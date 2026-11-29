"""Interactive dashboard: site/dashboard/index.html (self-contained, Plotly embedded, 5 tabs). Tab 1 = PUBLIC DATA about CDER;
tabs 2-5 = SIMULATED data for a fictional firm (never CDER). Run: python src/build_dashboard.py
"""
from __future__ import annotations

import pandas as pd

import subprocess

from common import FICT, OUT, REF, ROOT, SHORT, key_numbers
from content import AI_CASES, CDER_FACTS, INVENTORY, KPIS, OFFER
from dash_kit import build

K = key_numbers()
o = lambda n, **kw: pd.read_csv(OUT / f"{n}.csv", **kw)  # noqa: E731
rec = lambda df: df.round(4).to_dict("records")  # noqa: E731

k = o("kpi_site_month")
firm = k[k.site == "All sites"]
wip = o("wip_site")
data = {
    "dept": rec(o("public_dept", dtype={"dept": str})),
    "crea": rec(o("public_creations", dtype={"dept": str})),
    "eu": rec(o("public_eurostat")),
    "agencies": rec(pd.read_csv(REF / "sites_public.csv", dtype={"dept": str})),
    "firm": rec(firm[["month_start", "billed", "billed_r12", "billed_mom", "billed_yoy", "billed_r12_yoy", "realisation_r12", "wip_days", "dso",
                      "on_time_r12_pct", "retention_12m", "billed_year_end"]]),
    "wip": rec(wip[["site", "month_start", "wip_days"]]),
    "simpson": rec(o("simpson")),
    "farm": rec(o("real_farming").groupby(["grp", "yr"], as_index=False).realisation.mean()),
    "dso": rec(o("dso_segment")[["month_start", "segment", "dso"]]),
    "adopt": rec(o("adoption_week").query("report == 'Site performance'")),
    "adopt_all": rec(o("adoption_week").groupby(["week_start", "report"], as_index=False)[["active_managers", "managers"]].sum()),
    "merge": rec(o("merge_impact")),
    "close": rec(o("month_close").tail(8)),
    "leak": rec(o("churn_leakage")),
}
tests = o("tests")
ids = o("client_ids")
sig = o("signals")


def tbl(cols, rows):
    return "<table><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</table>"


def kpi(label, value, note, tag="sim"):
    t = {"sim": "SIMULATED", "pub": "PUBLIC DATA"}[tag]
    return f'<div class="card"><h2>{label} <span class="tag {tag}">{t}</span></h2><div class="big">{value}</div><p>{note}</p></div>'


def chart(id_, title, note="", tag="sim"):
    t = {"sim": "SIMULATED", "pub": "PUBLIC DATA"}[tag]
    return f'<div class="card"><h2>{title} <span class="tag {tag}">{t}</span></h2><div id="{id_}" class="plot"></div><p>{note}</p></div>'


sim_note = f'<p class="sub">Tabs 2-5: simulated data for {FICT}. Not CDER data; site names are codes (Site 01-19).</p>'
t1 = f"""<div class="kpis">{kpi("CDER agencies", "19", "over 6 departments (cder.fr agency sitemap)", "pub")}
{kpi("Agencies in the Marne", K["agencies_marne"], "Châlons-en-Champagne head office", "pub")}
{kpi("Business creations 2025", K["crea_6dept_2025"], "the 6 departments (INSEE)", "pub")}
{kpi("Accounting units", K["units_6dept"], "active 69.20Z legal units in the 6 departments (SIRENE)", "pub")}</div>
<div class="grid">{chart("p_ag", "CDER agencies by department", "Source: cder.fr agency sitemap, read 29 Nov 2026", "pub")}
{chart("p_den", "Accounting units per 10,000 business creations (2025)", "SIRENE counts (no names stored) / INSEE creations", "pub")}
{chart("p_crea", "Business creations, 2019 = 100", "INSEE Melodi, all legal forms. No cause attributed.", "pub")}
{chart("p_eu", "French accounting market (NACE M69.2), 2021 = 100", f"Eurostat SBS: enterprises {K['eu_ent']}; turnover {K['eu_turn']}", "pub")}
<div class="card"><h2>CDER, as stated by CDER <span class="tag pub">PUBLIC DATA</span></h2><ul>{"".join(f"<li>{f}</li>" for f in CDER_FACTS)}</ul>
<p>Source: <a href="{OFFER}">job offer</a> published 17 Nov 2026 on CDER's careers portal (read 29 Nov 2026). No CDER internal data is used anywhere in this study.</p></div>
<div class="card"><h2>The 19 agencies <span class="tag pub">PUBLIC DATA</span></h2><div class="scroll" id="agtable"></div></div></div>"""

t2 = f"""{sim_note}<div class="kpis">{kpi("Sources inventoried", "9", "3 tools + engagement letters, deadlines, client master, HR, training, usage")}
{kpi("SQL checks", K["tests"], "keys, double counting, totals, HR group size, bounds")}
{kpi("Clients under two IDs", K["dup_clients"], "after a database merge (Sept 2025), mapped")}
{kpi("Hours missing on the 5th", K["late_entry"], "of last month's hours: month closed on the 10th")}</div>
<div class="grid">{chart("p_merge", "Site 19 unbilled WIP: raw IDs vs mapped", "Raw IDs never match an invoice: a false WIP build-up")}
{chart("p_close", "Hours of the month still missing on the 5th", "0 % on the 10th")}
<div class="card"><h2>Client IDs before / after the mapping <span class="tag sim">SIMULATED</span></h2>{tbl(["Check", "Before", "After"], ids.values.tolist())}</div>
<div class="card"><h2>Data inventory (owners are roles) <span class="tag sim">SIMULATED</span></h2><div class="scroll">{tbl(["Source", "File", "Owner", "Refresh", "Key", "Issue"], [r[:6] for r in INVENTORY])}</div></div>
<div class="card"><h2>Automated checks <span class="tag sim">SIMULATED</span></h2><div class="scroll">{tbl(["Test", "Passed", "Detail"], tests.values.tolist())}</div></div>
<div class="card"><h2>KPI dictionary (15) <span class="tag sim">SIMULATED</span></h2><div class="scroll">{tbl(["KPI", "Definition", "Threshold", "Trap"], [[a, b, g, h] for a, b, c, d, e, f, g, h in KPIS])}</div></div></div>"""

t3 = f"""{sim_note}<div class="kpis">{kpi("Fees, rolling 12 months", K["r12_oct26"], f"Oct 2026, {K['r12_yoy_oct26']} vs the previous 12 months")}
{kpi("Realisation 2026 YTD", K["real_ytd26"], f"vs {K['real_ytd25']} in Jan-Oct 2025 (see the mix effect, tab 4)")}
{kpi("WIP days, Oct 2026", K["wip_firm_oct26"], "unbilled time / daily production (3 months)")}
{kpi("DSO, Oct 2026", K["dso_firm_oct26"], f"overdue share {K['overdue_oct26']}")}
{kpi("Deadlines on time 2026", K["ontime_ytd26"], "simulated filing calendar")}
{kpi("Client retention 12 m", K["retention_oct26"], f"{K['active_oct26']} active clients")}</div>
<div class="grid">{chart("p_fees", "Billed fees by month and rolling 12 months", f"December 2025: {K['dec_mom']} vs November, {K['dec_yoy']} vs Dec 2024: seasonal, not escalated")}
{chart("p_real", "Realisation, rolling 12 months")}
{chart("p_wipf", "WIP days (firm)", "Seasonal: compare with the firm or with last year")}
{chart("p_dsof", "DSO and deadlines on time (rolling 12 months)")}</div>"""

t4 = f"""{sim_note}<div class="kpis">{kpi("WIP days, Site 07", K["wip_s07_oct26"], f"vs {K['wip_firm_oct26']} for the firm: about {K['wip_excess']} not invoiced")}
{kpi("Realisation, total", K["simpson_total"], f"while every service line moved {K['simpson_lines']}")}
{kpi("Missing indexation", K["idx_gap"], f"a year, Farming at 4 sites ({K['idx_engagements']} engagements)")}
{kpi("Winegrowing DSO", K["dso_wine_oct26"], f"{K['dso_wine_delta']} in a year: about {K['wine_cash']} of cash")}</div>
<div class="grid">{chart("p_wip", "WIP days by site (pick sites in the legend)", "Site 07 in red; 3 departures not replaced in Feb 2026")}
{chart("p_simp", "Realisation by service line, Jan-Oct 2025 vs 2026", "Mix effect (Simpson's paradox): payroll grew and has the highest realisation")}
{chart("p_farm", "Farming realisation: indexation applied vs not", "Sites 03, 06, 11, 14 kept 2025 fees in 2026")}
{chart("p_dso", "DSO by client segment", "Winegrowing +15 days from Nov 2025 (simulated event)")}
<div class="card" style="grid-column: 1 / -1"><h2>Signal triage (written rules) <span class="tag sim">SIMULATED</span></h2><div class="scroll">{tbl(["Signal", "Entity", "Period", "Classification", "Rule"], sig[["signal", "entity", "period", "classification", "rule"]].values.tolist())}</div></div></div>"""

t5 = f"""{sim_note}<div class="kpis">{kpi("Zone C adoption", f"{K['adopt_pre']} → {K['adopt_post']}", "managers opening 'Site performance' each week, before / after coaching")}
{kpi("Weekly views, Zone C", K["views_ratio"], "after one coaching session (week of 11 May 2026)")}
{kpi("Churn score with leak", f"AUC {K['auc_leak']}", "termination_reason is filled after a client leaves")}
{kpi("Churn score, fixed", f"AUC {K['auc_clean']}", "honest, modest: a call list, not an automated decision")}</div>
<div class="grid">{chart("p_ad", "'Site performance' adoption by zone (4-week average)", "Share of managers with at least one view in the week")}
{chart("p_adall", "Adoption by report (all zones)")}
{chart("p_leak", "Churn-risk score: AUC with and without the leaking field")}
<div class="card"><h2>Data and AI backlog, scored 1-5 <span class="tag sim">SIMULATED</span></h2><div class="scroll">{tbl(["Use case", "Value", "Feasibility", "Risk", "Data", "Approach"], [list(r) for r in AI_CASES])}</div>
<p>No LLM is called in this study. Guardrails: confidentiality and professional secrecy, GDPR principles, human validation, no automated decision; the firm's legal and compliance teams decide.</p></div></div>"""

js = r"""
const M = r => r.month_start; const firm = D.firm;
// tab 1
P('p_ag', [{type:'bar', orientation:'h', y:D.dept.map(r=>r.dept+' '+r.dept_name).reverse(), x:D.dept.map(r=>r.cder_agencies).reverse(), marker:{color:D.dept.map(r=>r.dept==='51'?C.a:C.grey).reverse()}}], {margin:{l:130,r:15,t:10,b:35}, xaxis:{title:'agencies'}});
P('p_den', [{type:'bar', orientation:'h', y:D.dept.map(r=>r.dept+' '+r.dept_name).reverse(), x:D.dept.map(r=>r.units_per_10k_creations).reverse(), text:D.dept.map(r=>r.accounting_units+' units').reverse(), textposition:'auto', marker:{color:C.grey}}], {margin:{l:130,r:15,t:10,b:35}});
const depts = [...new Set(D.crea.map(r=>r.dept))];
P('p_crea', depts.map(d => { const g = D.crea.filter(r=>r.dept===d && r.year>=2019); const b = g[0].creations; return {x:g.map(r=>r.year), y:g.map(r=>r.creations/b*100), name:d+' '+g[0].dept_name, line:{width:d==='51'?3:1.2, color:d==='51'?C.a:undefined}}; }), {});
P('p_eu', [['enterprises','Enterprises',C.grey],['persons_employed','Persons employed',C.a],['net_turnover_meur','Net turnover',C.org]].map(([c,n,col]) => ({x:D.eu.map(r=>r.year), y:D.eu.map(r=>r[c]/D.eu[0][c]*100), name:n, line:{color:col}})), {xaxis:{dtick:1}});
document.getElementById('agtable').innerHTML = '<table><tr><th>Agency</th><th>Department</th></tr>' + D.agencies.map(r=>`<tr><td>${r.agency}</td><td>${r.dept} ${r.dept_name}</td></tr>`).join('') + '</table>';
// tab 2
P('p_merge', [{x:D.merge.map(M), y:D.merge.map(r=>r.wip_unmapped), name:'Raw IDs', line:{color:C.bad}}, {x:D.merge.map(M), y:D.merge.map(r=>r.wip_mapped), name:'After mapping', line:{color:C.a}}], {yaxis:{title:'€'}});
P('p_close', [{type:'bar', x:D.close.map(M), y:D.close.map(r=>r.missing_on_5th*100), marker:{color:C.org}, name:'missing on the 5th'}], {yaxis:{title:'%'}});
// tab 3
P('p_fees', [{type:'bar', x:firm.map(M), y:firm.map(r=>r.billed), name:'Billed fees', marker:{color:firm.map(r=>r.month_start.endsWith('12-01')?C.org:C.grey)}},
             {x:firm.map(M), y:firm.map(r=>r.month_start>='2024-12-01'?r.billed_r12/12:null), name:'Rolling 12 months / 12', line:{color:C.a, width:2}}], {yaxis:{title:'€'}});
P('p_real', [{x:firm.map(M).slice(11), y:firm.map(r=>r.realisation_r12*100).slice(11), name:'Realisation R12', line:{color:C.a}}], {yaxis:{title:'%'}});
P('p_wipf', [{x:firm.map(M).slice(2), y:firm.map(r=>r.wip_days).slice(2), name:'WIP days', line:{color:C.a}}], {yaxis:{title:'days'}});
P('p_dsof', [{x:firm.map(M).slice(2), y:firm.map(r=>r.dso).slice(2), name:'DSO (days)', line:{color:C.org}}, {x:firm.map(M).slice(11), y:firm.map(r=>r.on_time_r12_pct*100).slice(11), name:'On time % (R12)', yaxis:'y2', line:{color:C.ok}}],
     {yaxis:{title:'days'}, yaxis2:{overlaying:'y', side:'right', title:'%', range:[80,100]}});
// tab 4
const sites = [...new Set(D.wip.map(r=>r.site))];
P('p_wip', sites.map(s => { const g = D.wip.filter(r=>r.site===s && r.month_start>='2025-01-01'); return {x:g.map(M), y:g.map(r=>r.wip_days), name:s,
  visible:(s==='Site 07'||s==='All sites')?true:'legendonly', line:{color:s==='Site 07'?C.bad:(s==='All sites'?C.grey:undefined), width:s==='Site 07'?3:1.5}}; }), {legend:{orientation:'v', x:1.02, y:1}, margin:{l:50,r:90,t:10,b:45}});
const order = ['BK','AA','PAY','LEG','ADV','Total']; const sp = order.map(s=>D.simpson.find(r=>r.service===s));
P('p_simp', [{type:'bar', x:order, y:sp.map(r=>r.real_2025*100), name:'Jan-Oct 2025', marker:{color:C.grey}}, {type:'bar', x:order, y:sp.map(r=>r.real_2026*100), name:'Jan-Oct 2026', marker:{color:sp.map(r=>r.delta<0?C.bad:C.ok)}, text:sp.map(r=>(r.delta>0?'+':'')+(r.delta*100).toFixed(2)+' pt'), textposition:'outside'}], {yaxis:{range:[70,125], title:'%'}});
const grps = [...new Set(D.farm.map(r=>r.grp))];
P('p_farm', [2025,2026].map(y => ({type:'bar', x:grps, y:grps.map(g=>D.farm.find(r=>r.grp===g && r.yr===y).realisation*100), name:'Jan-Oct '+y, marker:{color:y===2025?C.grey:C.a}})), {yaxis:{range:[75,95], title:'%'}});
const segs = [...new Set(D.dso.map(r=>r.segment))];
P('p_dso', segs.map(s => { const g = D.dso.filter(r=>r.segment===s && r.month_start>='2025-01-01'); return {x:g.map(M), y:g.map(r=>r.dso), name:s, line:{color:s==='Winegrowing'?C.org:undefined, width:s==='Winegrowing'?3:1}}; }), {yaxis:{title:'days'}});
// tab 5
const zones = [...new Set(D.adopt.map(r=>r.zone))];
const roll = (a, n) => a.map((_, i) => { const w = a.slice(Math.max(0, i-n+1), i+1); return w.reduce((x,y)=>x+y,0)/w.length; });
P('p_ad', zones.map(z => { const g = D.adopt.filter(r=>r.zone===z); return {x:g.map(r=>r.week_start), y:roll(g.map(r=>r.adoption*100), 4), name:z, line:{color:z==='Zone C'?C.bad:undefined, width:z==='Zone C'?3:1.2}}; }),
  {yaxis:{range:[0,100], title:'%'}, shapes:[{type:'line', x0:'2026-05-11', x1:'2026-05-11', y0:0, y1:100, line:{dash:'dash', color:C.grey}}]});
const reps = [...new Set(D.adopt_all.map(r=>r.report))];
P('p_adall', reps.map(rp => { const g = D.adopt_all.filter(r=>r.report===rp); return {x:g.map(r=>r.week_start), y:roll(g.map(r=>r.active_managers/r.managers*100), 4), name:rp}; }), {yaxis:{range:[0,100], title:'%'}});
P('p_leak', [{type:'bar', orientation:'h', y:['With termination_reason','Without (fixed)'], x:[D.leak[0].auc, D.leak[1].auc], marker:{color:[C.bad, C.a]}, text:[D.leak[0].auc.toFixed(2), D.leak[1].auc.toFixed(2)], textposition:'inside'}], {xaxis:{range:[0,1], title:'AUC (0.5 = random)'}, margin:{l:170,r:15,t:10,b:45}});
"""
build(SHORT, f"Power BI KPI steering case study · tab 1 = public data about CDER · tabs 2-5 = simulated data for {FICT}",
      [("1 · CDER & territory", t1), ("2 · Data foundation", t2), ("3 · Executive KPIs", t3), ("4 · Performance drivers", t4), ("5 · Adoption & AI", t5)],
      data, js)

# README capture: the 'Performance drivers' tab, rendered by Edge headless (light theme)
from pdf_kit import _edge  # noqa: E402

png = ROOT / "docs" / "img" / "dashboard_drivers.png"
url = (ROOT / "site" / "dashboard" / "index.html").resolve().as_uri() + "?tab=t4&theme=light"
subprocess.run([_edge(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1400,1000", "--virtual-time-budget=4000",
                f"--screenshot={png}", url], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("capture:", png.relative_to(ROOT) if png.exists() else "not created")

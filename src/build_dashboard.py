"""Tableau de bord interactif : site/dashboard/index.html (autonome, Plotly intégré, 5 onglets, en français).
Onglet 1 = DONNÉES PUBLIQUES sur CDER ; onglets 2 à 5 = données SIMULÉES d'un cabinet fictif (jamais CDER).
Lancer : python src/build_dashboard.py
"""
from __future__ import annotations

import subprocess

import pandas as pd

from common import FICT_FR, OUT, REF, ROOT, SHORT_FR, key_numbers_fr
from content_fr import AI_CASES, CDER_FACTS, CHECKS_FR, CLASS_FR, INVENTORY, KPIS, OFFER, SIGNALS_FR, TESTS_FR
from dash_kit import build

K = key_numbers_fr()
o = lambda n, **kw: pd.read_csv(OUT / f"{n}.csv", **kw)  # noqa: E731
rec = lambda df: df.round(4).to_dict("records")  # noqa: E731
SEG_FR = {"Farming": "Agriculture", "Winegrowing": "Viticulture", "Trades & retail": "Artisans et commerçants",
          "Liberal professions": "Professions libérales", "Business creators": "Créateurs"}
SRV_FR = {"BK": "Tenue comptable", "AA": "Comptes annuels", "PAY": "Paie", "LEG": "Juridique", "ADV": "Conseil", "Total": "Total"}
GRP_FR = {"Indexation applied": "Indexation appliquée", "Indexation not applied": "Indexation non appliquée"}

k = o("kpi_site_month")
firm = k[k.site == "All sites"]
wip = o("wip_site").replace({"site": {"All sites": "Cabinet"}})
dso = o("dso_segment")[["month_start", "segment", "dso"]]
dso["segment"] = dso.segment.map(SEG_FR)
simp = o("simpson")
simp["label"] = simp.service.map(SRV_FR)
farm = o("real_farming").groupby(["grp", "yr"], as_index=False).realisation.mean()
farm["grp"] = farm.grp.map(GRP_FR)
data = {
    "dept": rec(o("public_dept", dtype={"dept": str})),
    "crea": rec(o("public_creations", dtype={"dept": str})),
    "eu": rec(o("public_eurostat")),
    "agencies": rec(pd.read_csv(REF / "sites_public.csv", dtype={"dept": str})),
    "firm": rec(firm[["month_start", "billed", "billed_r12", "billed_mom", "billed_yoy", "billed_r12_yoy", "realisation_r12", "wip_days", "dso",
                      "on_time_r12_pct", "retention_12m", "billed_year_end"]]),
    "wip": rec(wip[["site", "month_start", "wip_days"]]),
    "simpson": rec(simp), "farm": rec(farm), "dso": rec(dso),
    "adopt": rec(o("adoption_week").query("report == 'Site performance'")),
    "adopt_all": rec(o("adoption_week").groupby(["week_start", "report"], as_index=False)[["active_managers", "managers"]].sum()),
    "merge": rec(o("merge_impact")), "close": rec(o("month_close").tail(8)), "leak": rec(o("churn_leakage")),
}
tests = o("tests")
ids = o("client_ids")
sig = o("signals")


def tbl(cols, rows):
    return "<table><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</table>"


def tag(t):
    return {"sim": '<span class="tag sim">SIMULÉ</span>', "pub": '<span class="tag pub">DONNÉES PUBLIQUES</span>'}[t]


def kpi(label, value, note, t="sim"):
    return f'<div class="card"><h2>{label} {tag(t)}</h2><div class="big">{value}</div><p>{note}</p></div>'


def chart(id_, title, note="", t="sim"):
    return f'<div class="card"><h2>{title} {tag(t)}</h2><div id="{id_}" class="plot"></div><p>{note}</p></div>'


tests_rows = [[f"{r.test.split()[0]} {TESTS_FR.get(r.test.split()[0], r.test)}", "oui" if r.passed else "NON", r.detail] for r in tests.itertuples()]
sig_rows = [[SIGNALS_FR.get(r.signal, (r.signal, r.rule))[0], SEG_FR.get(r.entity, r.entity).replace("All sites", "Tous les sites").replace("All service lines", "Toutes les missions").replace("Farming", "Agriculture"),
             r.period, CLASS_FR.get(r.classification, r.classification), SIGNALS_FR.get(r.signal, (r.signal, r.rule))[1]] for r in sig.itertuples()]
sim_note = f'<p class="sub">Onglets 2 à 5 : données simulées pour {FICT_FR}. Ce ne sont pas des données de CDER ; les sites sont des codes (Site 01 à 19).</p>'

t1 = f"""<div class="kpis">{kpi("Agences CDER", "19", "sur 6 départements (sitemap des agences de cder.fr)", "pub")}
{kpi("Agences dans la Marne", K["agencies_marne"], "siège à Châlons-en-Champagne", "pub")}
{kpi("Créations d'entreprises 2025", K["crea_6dept_2025"], "dans les 6 départements (INSEE)", "pub")}
{kpi("Unités comptables", K["units_6dept"], "unités légales 69.20Z actives dans les 6 départements (SIRENE)", "pub")}</div>
<div class="grid">{chart("p_ag", "Agences CDER par département", "Source : sitemap des agences de cder.fr, lu le 29 nov. 2026", "pub")}
{chart("p_den", "Unités comptables pour 10 000 créations d'entreprises (2025)", "Comptages SIRENE (aucun nom stocké) / créations INSEE", "pub")}
{chart("p_crea", "Créations d'entreprises, base 100 en 2019", "INSEE Melodi, toutes formes juridiques. Aucune cause attribuée.", "pub")}
{chart("p_eu", "Marché français de l'expertise comptable (NACE M69.2), base 100 en 2021", f"Eurostat SBS : entreprises {K['eu_ent']} ; chiffre d'affaires {K['eu_turn']}", "pub")}
<div class="card"><h2>CDER, tel que publié {tag("pub")}</h2><ul>{"".join(f"<li>{f}</li>" for f in CDER_FACTS)}</ul>
<p>Source : <a href="{OFFER}">offre d'emploi</a> publiée le 17 nov. 2026 sur le portail carrières de CDER (lue le 29 nov. 2026). Aucune donnée interne de CDER n'est utilisée dans cette étude.</p></div>
<div class="card"><h2>Les 19 agences {tag("pub")}</h2><div class="scroll" id="agtable"></div></div></div>"""

t2 = f"""{sim_note}<div class="kpis">{kpi("Sources inventoriées", "9", "3 outils + lettres de mission, échéances, référentiel clients, RH, formation, usage")}
{kpi("Contrôles SQL", K["tests"], "clés, double comptage, totaux, taille des groupes RH, bornes")}
{kpi("Clients sous deux identifiants", K["dup_clients"], "après une fusion de bases (sept. 2025), rapprochés")}
{kpi("Heures manquantes le 5", K["late_entry"], "des heures du mois précédent : mois clos le 10")}</div>
<div class="grid">{chart("p_merge", "Encours non facturé du site 19 : identifiants bruts vs rapprochés", "Les identifiants bruts ne trouvent jamais leur facture : fausse accumulation de WIP")}
{chart("p_close", "Heures du mois encore manquantes le 5", "0 % le 10")}
<div class="card"><h2>Identifiants clients avant / après correspondance {tag("sim")}</h2>{tbl(["Contrôle", "Avant", "Après"], [[CHECKS_FR.get(a, a), b, c] for a, b, c in ids.values.tolist()])}</div>
<div class="card"><h2>Inventaire des données (propriétaires = rôles) {tag("sim")}</h2><div class="scroll">{tbl(["Source", "Fichier", "Propriétaire", "Fréquence", "Clé", "Problème"], [r[:6] for r in INVENTORY])}</div></div>
<div class="card"><h2>Contrôles automatiques {tag("sim")}</h2><div class="scroll">{tbl(["Test", "Réussi", "Détail"], tests_rows)}</div></div>
<div class="card"><h2>Dictionnaire des KPI (15) {tag("sim")}</h2><div class="scroll">{tbl(["KPI", "Définition", "Seuil", "Piège"], [list(r) for r in KPIS])}</div></div></div>"""

t3 = f"""{sim_note}<div class="kpis">{kpi("Honoraires, cumul 12 mois", K["r12_oct26"], f"oct. 2026, {K['r12_yoy_oct26']} par rapport aux 12 mois précédents")}
{kpi("Réalisation 2026 (janv.-oct.)", K["real_ytd26"], f"contre {K['real_ytd25']} en janv.-oct. 2025 (voir l'effet de mix, onglet 4)")}
{kpi("Jours de WIP, oct. 2026", K["wip_firm_oct26"], "temps non facturés / production par jour (3 mois)")}
{kpi("DSO, oct. 2026", K["dso_firm_oct26"], f"part échue : {K['overdue_oct26']}")}
{kpi("Échéances à temps 2026", K["ontime_ytd26"], "calendrier fiscal simulé")}
{kpi("Rétention clients 12 mois", K["retention_oct26"], f"{K['active_oct26']} clients actifs")}</div>
<div class="grid">{chart("p_fees", "Honoraires facturés par mois et cumul 12 mois", f"Décembre 2025 : {K['dec_mom']} par rapport à novembre, {K['dec_yoy']} par rapport à déc. 2024 : saisonnier, non remonté")}
{chart("p_real", "Taux de réalisation, cumul 12 mois")}
{chart("p_wipf", "Jours de WIP (cabinet)", "Saisonnier : comparer au cabinet ou à l'année précédente")}
{chart("p_dsof", "DSO et échéances à temps (cumul 12 mois)")}</div>"""

t4 = f"""{sim_note}<div class="kpis">{kpi("Jours de WIP, site 07", K["wip_s07_oct26"], f"contre {K['wip_firm_oct26']} pour le cabinet : environ {K['wip_excess']} non facturés")}
{kpi("Réalisation, total", K["simpson_total"], f"alors que chaque mission évolue de {K['simpson_lines']}")}
{kpi("Indexation manquante", K["idx_gap"], f"par an, agriculture sur 4 sites ({K['idx_engagements']} lettres de mission)")}
{kpi("DSO viticulture", K["dso_wine_oct26"], f"{K['dso_wine_delta']} en un an : environ {K['wine_cash']} de trésorerie")}</div>
<div class="grid">{chart("p_wip", "Jours de WIP par site (choisir les sites dans la légende)", "Site 07 en rouge ; 3 départs non remplacés en févr. 2026")}
{chart("p_simp", "Réalisation par mission, janv.-oct. 2025 vs 2026", "Effet de mix (paradoxe de Simpson) : la paie progresse et a la réalisation la plus haute")}
{chart("p_farm", "Réalisation en agriculture : indexation appliquée ou non", "Les sites 03, 06, 11 et 14 ont gardé les honoraires 2025 en 2026")}
{chart("p_dso", "DSO par segment de clients", "Viticulture +15 jours depuis nov. 2025 (événement simulé)")}
<div class="card" style="grid-column: 1 / -1"><h2>Tri des signaux (règles écrites) {tag("sim")}</h2><div class="scroll">{tbl(["Signal", "Périmètre", "Période", "Classement", "Règle"], sig_rows)}</div></div></div>"""

t5 = f"""{sim_note}<div class="kpis">{kpi("Adoption, zone C", f"{K['adopt_pre']} → {K['adopt_post']}", "managers ouvrant « Site performance » chaque semaine, avant / après l'accompagnement")}
{kpi("Vues hebdomadaires, zone C", K["views_ratio"], "après une session d'accompagnement (semaine du 11 mai 2026)")}
{kpi("Score d'attrition avec fuite", f"AUC {K['auc_leak']}", "termination_reason est rempli après le départ du client")}
{kpi("Score d'attrition corrigé", f"AUC {K['auc_clean']}", "honnête et modeste : une liste d'appels, pas une décision automatique")}</div>
<div class="grid">{chart("p_ad", "Adoption de « Site performance » par zone (moyenne 4 semaines)", "Part des managers ayant au moins une vue dans la semaine")}
{chart("p_adall", "Adoption par rapport (toutes zones)")}
{chart("p_leak", "Score d'attrition : AUC avec et sans le champ qui fuit")}
<div class="card"><h2>Backlog data et IA, noté de 1 à 5 {tag("sim")}</h2><div class="scroll">{tbl(["Cas d'usage", "Valeur", "Faisabilité", "Risque", "Données", "Approche"], [list(r) for r in AI_CASES])}</div>
<p>Aucun LLM n'est appelé dans cette étude. Garde-fous : confidentialité et secret professionnel, principes du RGPD, validation humaine, aucune décision automatique ; les équipes juridique et conformité décident.</p></div></div>"""

js = r"""
const M = r => r.month_start; const firm = D.firm;
// onglet 1
P('p_ag', [{type:'bar', orientation:'h', y:D.dept.map(r=>r.dept+' '+r.dept_name).reverse(), x:D.dept.map(r=>r.cder_agencies).reverse(), marker:{color:D.dept.map(r=>r.dept==='51'?C.a:C.grey).reverse()}}], {margin:{l:130,r:15,t:10,b:35}, xaxis:{title:'agences'}});
P('p_den', [{type:'bar', orientation:'h', y:D.dept.map(r=>r.dept+' '+r.dept_name).reverse(), x:D.dept.map(r=>r.units_per_10k_creations).reverse(), text:D.dept.map(r=>r.accounting_units+' unités').reverse(), textposition:'auto', marker:{color:C.grey}}], {margin:{l:130,r:15,t:10,b:35}});
const depts = [...new Set(D.crea.map(r=>r.dept))];
P('p_crea', depts.map(d => { const g = D.crea.filter(r=>r.dept===d && r.year>=2019); const b = g[0].creations; return {x:g.map(r=>r.year), y:g.map(r=>r.creations/b*100), name:d+' '+g[0].dept_name, line:{width:d==='51'?3:1.2, color:d==='51'?C.a:undefined}}; }), {});
P('p_eu', [['enterprises','Entreprises',C.grey],['persons_employed','Personnes occupées',C.a],['net_turnover_meur',"Chiffre d'affaires net",C.org]].map(([c,n,col]) => ({x:D.eu.map(r=>r.year), y:D.eu.map(r=>r[c]/D.eu[0][c]*100), name:n, line:{color:col}})), {xaxis:{dtick:1}});
document.getElementById('agtable').innerHTML = '<table><tr><th>Agence</th><th>Département</th></tr>' + D.agencies.map(r=>`<tr><td>${r.agency}</td><td>${r.dept} ${r.dept_name}</td></tr>`).join('') + '</table>';
// onglet 2
P('p_merge', [{x:D.merge.map(M), y:D.merge.map(r=>r.wip_unmapped), name:'Identifiants bruts', line:{color:C.bad}}, {x:D.merge.map(M), y:D.merge.map(r=>r.wip_mapped), name:'Après correspondance', line:{color:C.a}}], {yaxis:{title:'€'}});
P('p_close', [{type:'bar', x:D.close.map(M), y:D.close.map(r=>r.missing_on_5th*100), marker:{color:C.org}, name:'manquant le 5'}], {yaxis:{title:'%'}});
// onglet 3
P('p_fees', [{type:'bar', x:firm.map(M), y:firm.map(r=>r.billed), name:'Honoraires facturés', marker:{color:firm.map(r=>r.month_start.endsWith('12-01')?C.org:C.grey)}},
             {x:firm.map(M), y:firm.map(r=>r.month_start>='2024-12-01'?r.billed_r12/12:null), name:'Cumul 12 mois / 12', line:{color:C.a, width:2}}], {yaxis:{title:'€'}});
P('p_real', [{x:firm.map(M).slice(11), y:firm.map(r=>r.realisation_r12*100).slice(11), name:'Réalisation 12 mois', line:{color:C.a}}], {yaxis:{title:'%'}});
P('p_wipf', [{x:firm.map(M).slice(2), y:firm.map(r=>r.wip_days).slice(2), name:'Jours de WIP', line:{color:C.a}}], {yaxis:{title:'jours'}});
P('p_dsof', [{x:firm.map(M).slice(2), y:firm.map(r=>r.dso).slice(2), name:'DSO (jours)', line:{color:C.org}}, {x:firm.map(M).slice(11), y:firm.map(r=>r.on_time_r12_pct*100).slice(11), name:'Échéances à temps % (12 mois)', yaxis:'y2', line:{color:C.ok}}],
     {yaxis:{title:'jours'}, yaxis2:{overlaying:'y', side:'right', title:'%', range:[80,100]}});
// onglet 4
const sites = [...new Set(D.wip.map(r=>r.site))];
P('p_wip', sites.map(s => { const g = D.wip.filter(r=>r.site===s && r.month_start>='2025-01-01'); return {x:g.map(M), y:g.map(r=>r.wip_days), name:s,
  visible:(s==='Site 07'||s==='Cabinet')?true:'legendonly', line:{color:s==='Site 07'?C.bad:(s==='Cabinet'?C.grey:undefined), width:s==='Site 07'?3:1.5}}; }), {legend:{orientation:'v', x:1.02, y:1}, margin:{l:50,r:90,t:10,b:45}});
const order = ['BK','AA','PAY','LEG','ADV','Total']; const sp = order.map(s=>D.simpson.find(r=>r.service===s)); const lab = sp.map(r=>r.label);
P('p_simp', [{type:'bar', x:lab, y:sp.map(r=>r.real_2025*100), name:'Janv.-oct. 2025', marker:{color:C.grey}}, {type:'bar', x:lab, y:sp.map(r=>r.real_2026*100), name:'Janv.-oct. 2026', marker:{color:sp.map(r=>r.delta<0?C.bad:C.ok)}, text:sp.map(r=>((r.delta>0?'+':'')+(r.delta*100).toFixed(2)).replace('.', ',')+' pt'), textposition:'outside'}], {yaxis:{range:[70,125], title:'%'}});
const grps = [...new Set(D.farm.map(r=>r.grp))];
P('p_farm', [2025,2026].map(y => ({type:'bar', x:grps, y:grps.map(g=>D.farm.find(r=>r.grp===g && r.yr===y).realisation*100), name:'Janv.-oct. '+y, marker:{color:y===2025?C.grey:C.a}})), {yaxis:{range:[75,95], title:'%'}});
const segs = [...new Set(D.dso.map(r=>r.segment))];
P('p_dso', segs.map(s => { const g = D.dso.filter(r=>r.segment===s && r.month_start>='2025-01-01'); return {x:g.map(M), y:g.map(r=>r.dso), name:s, line:{color:s==='Viticulture'?C.org:undefined, width:s==='Viticulture'?3:1}}; }), {yaxis:{title:'jours'}});
// onglet 5
const zones = [...new Set(D.adopt.map(r=>r.zone))];
const roll = (a, n) => a.map((_, i) => { const w = a.slice(Math.max(0, i-n+1), i+1); return w.reduce((x,y)=>x+y,0)/w.length; });
P('p_ad', zones.map(z => { const g = D.adopt.filter(r=>r.zone===z); return {x:g.map(r=>r.week_start), y:roll(g.map(r=>r.adoption*100), 4), name:z.replace('Zone', 'Zone'), line:{color:z==='Zone C'?C.bad:undefined, width:z==='Zone C'?3:1.2}}; }),
  {yaxis:{range:[0,100], title:'%'}, shapes:[{type:'line', x0:'2026-05-11', x1:'2026-05-11', y0:0, y1:100, line:{dash:'dash', color:C.grey}}]});
const reps = [...new Set(D.adopt_all.map(r=>r.report))];
P('p_adall', reps.map(rp => { const g = D.adopt_all.filter(r=>r.report===rp); return {x:g.map(r=>r.week_start), y:roll(g.map(r=>r.active_managers/r.managers*100), 4), name:rp}; }), {yaxis:{range:[0,100], title:'%'}});
P('p_leak', [{type:'bar', orientation:'h', y:['Avec termination_reason','Sans (corrigé)'], x:[D.leak[0].auc, D.leak[1].auc], marker:{color:[C.bad, C.a]}, text:[D.leak[0].auc.toFixed(2).replace('.', ','), D.leak[1].auc.toFixed(2).replace('.', ',')], textposition:'inside'}], {xaxis:{range:[0,1], title:'AUC (0,5 = hasard)'}, margin:{l:170,r:15,t:10,b:45}});
"""
build(SHORT_FR, f"Étude de cas Power BI sur le pilotage par les KPI · onglet 1 = données publiques sur CDER · onglets 2 à 5 = données simulées pour {FICT_FR}",
      [("1 · CDER et territoire", t1), ("2 · Fondations data", t2), ("3 · KPI de direction", t3), ("4 · Leviers de performance", t4), ("5 · Adoption et IA", t5)],
      data, js)

# capture pour le README : onglet « Leviers de performance », rendu par Edge sans interface (thème clair)
from pdf_kit import _edge  # noqa: E402

png = ROOT / "docs" / "img" / "dashboard_drivers.png"
url = (ROOT / "site" / "dashboard" / "index.html").resolve().as_uri() + "?tab=t4&theme=light"
subprocess.run([_edge(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1400,1000", "--virtual-time-budget=4000",
                f"--screenshot={png}", url], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("capture:", png.relative_to(ROOT) if png.exists() else "non créée")

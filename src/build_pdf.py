"""Construit site/report/cder_kpi_steering_case_study.pdf (en français) : 7 pages (0 à 6), 1600 x 900, fond gris-beige,
cartes blanches, titre = conclusion, étiquette DONNÉES PUBLIQUES / SIMULÉ sur chaque visuel, Segoe UI, Edge sans interface
(pdf_kit). Échoue si une carte déborde ou si le PDF n'a pas 7 pages. Lancer : python src/build_pdf.py
"""
from __future__ import annotations

import pandas as pd

import charts
import pdf_kit
from common import ACCESSED_FR, AI_FR, FICT_FR, OUT, TITLE_FR, key_numbers_fr
from content_fr import AI_CASES, CDER_FACTS, GUARDRAILS, INVENTORY, KPIS, MISSIONS, OFFER, ROADMAP, SIRENE_FACTS, SOURCES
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
.mission { font-size: 12.5px !important; }
"""
K = key_numbers_fr()
CH = charts.build_all()
REF = pd.read_csv(OUT / "validation.csv")
SIMT, PUBT = "SIMULÉ", "DONNÉES PUBLIQUES"
SRC_SIM = "Données simulées d'un cabinet fictif de taille comparable, pas CDER (graine 42)"
MEAS_FR = {"Billed fees": "Honoraires facturés", "Realisation %": "Taux de réalisation", "Billed fees R12": "Honoraires cumul 12 mois",
           "Unbilled WIP": "Encours non facturé", "WIP days": "Jours de WIP", "DSO": "DSO", "Adoption %": "Taux d'adoption"}
CTX_FR = {"Year 2025": "Année 2025", "Oct 2026": "Oct. 2026", "Jun 2026, Site 07": "Juin 2026, Site 07", "Oct 2026, Winegrowing": "Oct. 2026, viticulture",
          "Site performance, Zone C, weeks of 2 Mar - 4 May 2026": "Site performance, zone C, 2 mars - 4 mai 2026"}


def num(v: float) -> str:
    s = f"{v:,.4f}" if abs(v) < 10 else f"{v:,.0f}"
    return s.replace(",", " ").replace(".", ",")


def fig(key: str, title: str, tag: str, cap: str = "", cls: str = "") -> str:
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return card(f"<h2>{title}</h2><figure>{CH[key]}</figure>{c}", f"fig {cls}", tag)


pages = []
# ---------------------------------------------------------------- 0 synthèse
pages.append(page(0, "Fiabiliser les exports, définir les KPI, puis piloter : sur un cabinet simulé de la taille de CDER, ce plan retrouve 8 problèmes cachés sur 8 et écarte une fausse alerte",
    f"Un plan data de première année pour le nouveau poste de Data Analyst de CDER (offre du 17 nov. 2026). Partie réelle : faits publiés par CDER et données publiques. Partie simulée : {FICT_FR}.",
    ["SYNTHÈSE"], f"""<div class="grid4">
{tile("PROBLÈMES CACHÉS RETROUVÉS", K["events"], "dont la « croissance » de décembre, classée non remontée", SIMT)}
{tile("VALEURS PROUVÉES DEUX FOIS", K["validation"], f"référence SQL = tables du modèle (pandas) ; {K['tests']} contrôles SQL réussis", SIMT)}
{tile("JOURS DE WIP, SITE 07", K["wip_s07_oct26"], f"contre {K['wip_firm_oct26']} pour le cabinet en oct. 2026 : environ {K['wip_excess']} de temps non facturé", SIMT)}
{tile("DSO, VITICULTURE", K["dso_wine_oct26"], f"contre {K['dso_firm_oct26']} pour le cabinet ({K['dso_wine_delta']} en un an)", SIMT)}
</div>
<div class="grid-2-1-1 p0">
{card('''<h2>Cinq questions pour un premier data analyst</h2><ol class="qs">
<li>Quelles données les métiers produisent-ils déjà, et sont-elles fiables ? (M1)</li>
<li>Quels 15 KPI pilotent le cabinet, avec une définition et un propriétaire chacun ? (M2)</li>
<li>Un seul modèle Power BI peut-il servir la direction, la DAF et 19 sites ? (M3)</li>
<li>Quels leviers font vraiment bouger la performance, et quelles alertes sont fausses ? (M4)</li>
<li>Comment les managers adoptent-ils les indicateurs, et où la donnée et l'IA peuvent-elles aider ensuite ? (M5-M7)</li></ol>''')}
{card(f'''<h2>Trois recommandations pour la direction et la DAF</h2><ol class="reco">
<li><b>Fiabiliser d'abord les identifiants et la clôture du mois :</b> {K["dup_clients"]} clients avaient deux identifiants après une fusion de bases ; clôturer le mois le 10 ({K["late_entry"]} des heures manquent le 5).</li>
<li><b>Piloter en cumul 12 mois et en comparaison entre pairs :</b> le {K["dec_mom"]} de décembre était saisonnier ({K["dec_yoy"]} sur un an) ; le WIP se juge face au cabinet, pas au mois précédent.</li>
<li><b>Agir sur trois leviers :</b> retard de facturation du site 07, indexation des honoraires manquante ({K["idx_gap"]} par an) et retards de paiement en viticulture ({K["wine_cash"]} de trésorerie).</li></ol>''')}
{card(f'''<h2>Méthode</h2><ul class="small">
<li>Données publiques : offre d'emploi, sitemap des agences de cder.fr, comptages SIRENE, INSEE, Eurostat (lus le {ACCESSED_FR}).</li>
<li>Cabinet simulé : 19 sites, ~700 salariés, ~8 000 clients, janv. 2024 - oct. 2026, exports désordonnés de 3 outils, 8 événements cachés.</li>
<li>SQL DuckDB avec tests, seconde implémentation en pandas, projet Power BI en TMDL/PBIR avec RLS, classeur Excel à formules.</li>
<li>Aucune donnée interne de CDER n'est utilisée ni devinée.</li></ul>''')}
</div>""", "Sources : offre d'emploi CDER (17 nov. 2026), cder.fr, SIRENE, INSEE, Eurostat · données du cabinet simulé"))

# ---------------------------------------------------------------- 1 CDER et le poste
facts = "".join(f"<li>{f}</li>" for f in CDER_FACTS)
miss = "".join(f"<tr><td><b>{m}</b></td><td class='mission'>{t}</td><td>{p}</td></tr>" for m, t, p in MISSIONS)
pages.append(page(1, f"CDER sert un territoire rural et multi-départemental : {K['agencies_marne']} de ses 19 agences sont dans la Marne, où {K['crea_marne_2025']} entreprises ont été créées en 2025",
    "Faits publics uniquement. Les chiffres de CDER sont cités « as stated by CDER » ; SIRENE, INSEE et Eurostat donnent un contexte, sans cause attribuée à leurs évolutions.",
    ["DONNÉES PUBLIQUES"], f"""<div class="grid-2 auto" style="flex:0 0 300px">
{card(f'''<h2>CDER, tel que publié</h2><ul class="facts">{facts}<li>Secteurs servis (cder.fr) : agriculteurs et éleveurs, viticulteurs, artisans, commerçants, professions libérales, créateurs</li>
<li>{SIRENE_FACTS}</li></ul><p class="note">Offre : <a href="{OFFER}">portail carrières de CDER</a>, Data Analyst (H/F), publiée le 17 nov. 2026, lue le {ACCESSED_FR}. Une création de poste, en lien avec la Direction générale, la DAF et tous les métiers.</p>''', tag=PUBT)}
{card(f'''<h2>Les sept missions de l'offre, et où l'étude y répond</h2><table class="small">{miss}</table>''', tag=PUBT)}
</div>
<div class="grid4 fill">
{fig("agencies", "19 agences sur 6 départements", PUBT)}
{fig("density", f"{K['units_6dept']} unités comptables actives dans les 6 départements", PUBT, f"Comptages SIRENE d'unités légales ayant un établissement 69.20Z actif (région Grand Est : {K['units_r44']})")}
{fig("creations", f"{K['crea_6dept_2025']} créations d'entreprises en 2025 (6 départements)", PUBT, "INSEE : toutes formes juridiques, micro-entrepreneurs compris")}
{fig("eurostat", "Marché français de l'expertise comptable (M69.2), 2021-2024", PUBT, f"Entreprises {K['eu_ent']} ; personnes occupées {K['eu_emp']} ; chiffre d'affaires {K['eu_turn']}")}
</div>""", f"Sources : offre d'emploi et sitemap des agences de cder.fr (lus le {ACCESSED_FR}) · SIRENE (Licence Ouverte) · INSEE Melodi (Licence Ouverte) · Eurostat SBS (CC BY 4.0)"))

# ---------------------------------------------------------------- 2 fondations et KPI
inv = table(["Source", "Propriétaire (rôle)", "Fréquence", "Problème trouvé", "Accès Power Query"],
            [[f"<b>{a}</b>", c, d, f, g] for a, b, c, d, e, f, g in [INVENTORY[i] for i in (0, 1, 3, 4, 5, 6)]])
kp = table(["KPI", "Définition", "Seuil", "Piège"], [[f"<b>{a}</b>", b, c, d] for a, b, c, d in [KPIS[i] for i in (1, 3, 5, 8, 9, 11)]])
pages.append(page(2, f"Avant tout tableau de bord : 9 sources inventoriées, {K['dup_clients']} doubles identifiants clients rapprochés, un mois clos le 10 et 15 KPI définis une seule fois",
    "M1 identifier, collecter et structurer · M2 concevoir les KPI de pilotage. Chaque règle est en SQL (sql/01-03) et contrôlée à chaque actualisation (sql/99_tests.sql).",
    ["SIMULÉ"], f"""<div class="grid-2-1-1 row" style="flex:1.45; grid-template-columns: 1.7fr 1fr 1fr">
{card(f"<h2>Inventaire des données (M1) : des rôles, jamais des noms</h2>{inv}", tag=SIMT)}
{fig("duplicates", f"{K['dup_clients']} clients sous deux identifiants après une fusion de bases", SIMT, "Sans correspondance, leurs temps ne trouvent jamais leur facture : WIP et nombre de clients gonflés")}
{fig("month_close", "Saisies tardives : clore le mois le 10", SIMT, f"{K['late_entry']} des heures du mois manquent encore le 5")}
</div>
<div class="grid-1-2 row">
{card(f'''<h2>Contrôles qualité ({K["tests"]} réussis)</h2><ul class="small">
<li><b>Clés :</b> factures et clients uniques ; une facture d'avancement par ligne de temps ; chaque libellé de mission et code de site normalisé.</li>
<li><b>Pas de double comptage :</b> correspondance un pour un ; aucun identifiant de production hors référentiel après correspondance.</li>
<li><b>Totaux :</b> honoraires du modèle = somme des factures ; heures du modèle = heures des exports.</li>
<li><b>Règle RH :</b> aucun groupe publié sous 5 personnes.</li>
<li><b>Bornes :</b> réalisation, DSO, jours de WIP et échéances dans des plages plausibles.</li>
<li><b>Signaux :</b> le pic de décembre est classé « non remonté ».</li></ul>''', tag=SIMT)}
{card(f"<h2>Dictionnaire des KPI (M2), extrait : 6 sur 15 (docs/kpi_dictionary.md)</h2>{kp}", tag=SIMT)}
</div>""", f"{SRC_SIM} · docs/data_inventory.md, docs/data_issues_log.md, docs/kpi_dictionary.md"))

# ---------------------------------------------------------------- 3 pilotage Power BI
star = """<div class="star">
<div class="box"><b>Date</b>quotidienne, table de dates marquée</div><div class="box fact"><b>Production</b>heures, valeur des temps, honoraires, temps facturés, WIP</div><div class="box"><b>Site</b>19 sites, 4 zones</div>
<div class="box"><b>Segment</b>5 segments de clients</div><div class="box fact"><b>Receivables</b>créances ouvertes et échues en fin de mois</div><div class="box"><b>Service</b>5 missions</div>
<div class="box sec"><b>SiteAccess</b>RLS « Site manager » (USERPRINCIPALNAME)</div><div class="box fact"><b>Deadlines · Clients</b>dues / à temps · actifs / nouveaux / perdus</div><div class="box"><b>_Measures</b>31 mesures DAX en 8 dossiers</div>
<div class="box"><b>Checks</b>tests SQL, actualisés</div><div class="box fact"><b>Staff · Usage</b>RH par site (>= 5) · vues des rapports</div><div class="box"><b>DataFolder</b>paramètre Power Query</div>
</div>"""
vr = REF.iloc[[0, 3, 6, 10, 11, 13, 16, 17, 23]]
val = table(["Mesure", "Contexte", "SQL", "Tables du modèle", ""],
            [[MEAS_FR.get(r.measure, r.measure), CTX_FR.get(r.context, r.context), num(r.sql), num(r.pandas),
              "<span class='st st-pass'>IDENTIQUE</span>" if r.match else "<span class='st st-fail'>ÉCART</span>"] for r in vr.itertuples()])
pages.append(page(3, f"Un seul modèle Power BI certifié pour la direction, la DAF et 19 sites : schéma en étoile, 31 mesures documentées, sécurité au niveau des lignes, {K['validation']} valeurs prouvées",
    "M3 Power BI. powerbi/CDERCaseStudy.pbip est généré en TMDL + PBIR (révisable dans Git) ; Power Query lit les CSV propres via un paramètre DataFolder.",
    ["SIMULÉ"], f"""<div class="grid-2 row" style="flex:1.25">
{card(f"<h2>Schéma en étoile (6 tables de faits, 4 dimensions)</h2>{star}", tag=SIMT)}
{card(f'''<h2>Quatre pages, une question chacune</h2><table class="small">
<tr><th>Page</th><th>Question pour le lecteur</th><th>Mesures clés</th></tr>
<tr><td><b>Executive</b></td><td>Croissons-nous, et le mois est-il normal pour la saison ?</td><td>Honoraires et croissance en cumul 12 mois, réalisation par mission, jours de WIP, DSO, rétention</td></tr>
<tr><td><b>Site performance</b></td><td>Quel site a besoin d'aide ce mois-ci, par rapport au cabinet ?</td><td>Jours de WIP par site, tableau de bord des sites</td></tr>
<tr><td><b>Billing & receivables</b></td><td>Qui paie en retard, et quelle trésorerie est immobilisée ?</td><td>Créances ouvertes et échues, DSO par segment</td></tr>
<tr><td><b>Deadlines & workload</b></td><td>Tiendrons-nous le calendrier fiscal avec l'équipe actuelle ?</td><td>Échéances à temps, heures par ETP de production, formation, adoption</td></tr></table>
<p class="small"><b>RLS « Site manager » :</b> la table Site est filtrée par LOOKUPVALUE(SiteAccess[Site], SiteAccess[UserPrincipalName], USERPRINCIPALNAME()) : chaque manager ne voit que son site (comptes fictifs example.com).</p>
<p class="small"><b>Classeur Excel</b> (excel/site_kpi_pack.xlsx) : un onglet par zone en SOMME.SI.ENS / RECHERCHEX et un onglet Controls : 9 totaux sur 9 égaux aux valeurs SQL.</p>''', tag=SIMT)}
</div>
<div class="grid-1-2 row">
{card('''<h2>Comment les chiffres sont prouvés</h2><ol class="small">
<li>SQL calcule chaque KPI (sql/04) et écrit les valeurs de référence.</li>
<li>pandas les recalcule à partir des tables exactes chargées par Power BI, avec la logique DAX (fenêtres DATESINPERIOD, stocks de fin de mois).</li>
<li>tests/dax_validation.dax contient les mêmes requêtes pour la vue de requête DAX de Power BI Desktop.</li>
<li>Limite honnête : le projet a été généré et validé sous forme de fichiers ; il n'a pas été ouvert dans Power BI Desktop pour cette étude.</li></ol>''', tag=SIMT)}
{card(f"<h2>Extrait de la validation ({K['validation']} identiques)</h2>{val}", tag=SIMT)}
</div>""", f"{SRC_SIM} · powerbi/, tests/dax_validation.dax, data/output/validation.csv"))

# ---------------------------------------------------------------- 4 leviers de performance
lev = table(["Levier", "Preuve", "Enjeu", "Action"], [
    ["<b>Retard de facturation, site 07</b>", f"WIP de {K['wip_s07_jun26']} en juin 2026 contre {K['wip_firm_jun26']} pour le cabinet ({K['wip_s07_jun25']} en juin 2025)", f"{K['wip_excess']} non facturés", "Renfort ou prêt de capacité ; revue de facturation hebdomadaire"],
    ["<b>Indexation des honoraires</b>", "Honoraires agricoles 2026 = 2025 aux sites 03, 06, 11, 14", f"{K['idx_gap']} par an ({K['idx_engagements']} lettres de mission)", "Appliquer au renouvellement ; ajouter le contrôle à la routine de janvier"],
    ["<b>Retards de paiement</b>", f"DSO viticulture de {K['dso_wine_oct26']} ({K['dso_wine_delta']})", f"{K['wine_cash']} de trésorerie", "Calendrier de relance par segment ; revoir les conditions de paiement"],
    ["<b>Mix, pas efficacité</b>", f"Réalisation totale {K['simpson_total']}, chaque mission {K['simpson_lines']}", "éviter un faux succès", "Présenter la réalisation par mission d'abord"],
])
pages.append(page(4, "Trois vrais leviers (retard de facturation du site 07, indexation manquante, retards de paiement en viticulture) et deux pièges : un décembre saisonnier et un effet de mix",
    "M4 analyser et mettre en évidence les leviers. Chaque signal est trié par une règle écrite (sql/05_drivers.sql, out_signals) avant d'arriver à un manager.",
    ["SIMULÉ"], f"""<div class="grid-2 row">
{fig("wip", f"Site 07 : jours de WIP doublés après 3 départs ({K['wip_s07_mar26']} en mars, {K['wip_s07_oct26']} en octobre)", SIMT, "Comparé au cabinet le même mois : le WIP est saisonnier")}
{fig("simpson", f"Réalisation en hausse de {K['simpson_total']} au total, en baisse dans chaque mission", SIMT, f"La paie (réalisation au-dessus de 100 %) passe de {K['pay_share']} des temps facturés : un effet de mix (paradoxe de Simpson)")}
</div>
<div class="grid-2-1-1 row">
{card(f"<h2>Leviers et enjeux</h2>{lev}", tag=SIMT)}
{fig("december", "Décembre : un pic, pas une croissance", SIMT)}
{fig("dso", "Les clients viticoles paient plus tard (simulé)", SIMT, "Depuis novembre 2025 ; aucun lien avec un fait réel")}
</div>""", f"{SRC_SIM} · data/output/signals.csv, simpson.csv, wip_site.csv, dso_segment.csv"))

# ---------------------------------------------------------------- 5 adoption, valorisation, IA
rm = table(["Quand", "Phase", "Livrables", "Critères de réussite"], [[f"<b>{a}</b>", b, c, d] for a, b, c, d in ROADMAP])
ai = table(["Cas d'usage", "Valeur", "Faisab.", "Risque", "Approche (aucun LLM dans l'étude)"], [[f"<b>{a}</b>", b, c, d, f] for a, b, c, d, e, f in AI_CASES])
pages.append(page(5, f"L'adoption se gagne, elle ne se décrète pas : une session d'accompagnement fait passer la zone C de {K['adopt_pre']} à {K['adopt_post']} de managers qui ouvrent leur rapport chaque semaine",
    "M5 accompagner les managers · M6 valoriser la donnée (plan sur 12 mois) · M7 nouveaux usages de la donnée et de l'IA (backlog noté, garde-fous, une fuite repérée).",
    ["SIMULÉ"], f"""<div class="grid-2 row">
{fig("adoption", f"Rapport « Site performance » : vues hebdomadaires {K['views_ratio']} en zone C après l'accompagnement", SIMT, "Guide manager : lire en 5 minutes, 3 questions, ce qu'un écart veut dire et ne veut pas dire (docs/manager_guide.md)")}
{card(f"<h2>Plan de valorisation de la donnée sur 12 mois (M6)</h2>{rm}", tag=SIMT)}
</div>
<div class="grid-2-1-1 row" style="flex:1.4; grid-template-columns: 1.7fr 0.85fr 1fr">
{card(f"<h2>Backlog data et IA (M7), noté de 1 à 5</h2>{ai}", tag=SIMT)}
{fig("leakage", "Un score d'attrition qui semblait parfait", SIMT, f"termination_reason est rempli après le départ du client : l'AUC de {K['auc_leak']} est une fuite ; score honnête : {K['auc_clean']}")}
{card("<h2>Garde-fous</h2><ul class='small'>" + "".join(f"<li>{g}</li>" for g in GUARDRAILS) + "</ul>", tag=SIMT)}
</div>""", f"{SRC_SIM} · docs/manager_guide.md, docs/data_value_plan.md, docs/ai_use_cases.md"))

# ---------------------------------------------------------------- 6 méthodes, limites, note IA
src = table(["Source", "Usage et licence", "Date"], [[f"<b>{a}</b>", b, c] for a, b, c in SOURCES])
pages.append(page(6, "Méthodes, limites et relance : les faits publics sont sourcés et datés, les chiffres simulés sont étiquetés et jamais présentés comme ceux de CDER",
    "Tout se relance en une commande (python run_all.py). Collecte respectueuse : User-Agent neutre, au plus 1 requête par seconde, aucun site bloqué réessayé.",
    ["DONNÉES PUBLIQUES", "SIMULÉ"], f"""<div class="grid-2 row p6">
{card(f"<h2>Sources publiques</h2>{src}<p class='note'>Les chiffres de CDER sont cités « as stated by CDER » d'après son offre d'emploi du 17 nov. 2026. SIRENE : comptages d'unités légales seulement, aucun nom, aucun dirigeant, aucune ligne stockée.</p>", tag=PUBT)}
{card(f'''<h2>Méthode</h2><ol>
<li>Collecter les données publiques (src/collect_public.py), avec cache et journal de chaque code HTTP.</li>
<li>Simuler {FICT_FR} : exports désordonnés de 3 outils, 8 événements cachés, graine 42 (src/simulate_firm.py).</li>
<li>Charger les fichiers bruts en texte, nettoyer et modéliser en SQL DuckDB, {K["tests"]} tests (sql/).</li>
<li>Seconde implémentation en pandas : {K["validation"]} valeurs de référence ; 8 événements sur 8 retrouvés à partir des sorties (src/compare_truth.py).</li>
<li>Générer le projet Power BI (TMDL/PBIR, RLS), le classeur Excel, le tableau de bord, ce rapport et le notebook.</li></ol>
<p><b>Note sur l'IA.</b> {AI_FR}</p>''', tag=SIMT)}
</div>
<div class="grid-2 auto" style="flex:0 0 250px">
{card('''<h2>Limites</h2><ul class="small">
<li>Aucune donnée interne de CDER : le cabinet des pages 2 à 5 est fictif ; sa taille est calée sur les chiffres publiés par CDER, sa productivité sur Eurostat (ordre de grandeur).</li>
<li>Les échéances suivent un calendrier simulé : rien ici n'est un conseil fiscal, juridique ou social.</li>
<li>Le projet Power BI a été validé sous forme de fichiers (tables du modèle + requêtes DAX), sans ouverture dans Power BI Desktop.</li>
<li>Les évolutions publiques (créations d'entreprises, croissance du marché) sont montrées sans cause attribuée.</li></ul>''', tag=PUBT)}
{card('''<h2>Relancer</h2><ol class="small"><li>pip install -r requirements.txt</li><li>python run_all.py (ne collecte que ce qui manque, puis reconstruit tout)</li>
<li>Power BI Desktop : ouvrir powerbi/CDERCaseStudy.pbip, régler DataFolder sur &lt;clone&gt;&#92;data&#92;, actualiser, lancer tests/dax_validation.dax</li></ol>''', tag=SIMT)}
</div>""", "Sources : voir le tableau · données simulées produites par src/simulate_firm.py"))

render(pages, TITLE_FR, expected_pages=7)

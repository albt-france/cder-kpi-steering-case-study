"""Écrit README.md et site/index.html (accueil GitHub Pages), en français, à partir des chiffres clés.
Lancer : python src/build_readme.py"""
from __future__ import annotations

from common import AI_FR, FICT_FR, FOOT_FR, OFFER_URL, PAGES_URL, PDF_NAME, ROOT, SITE, TITLE_FR, key_numbers_fr

K = key_numbers_fr()
results = [
    f"**{K['events']} problèmes cachés retrouvés** à partir des seules sorties, dont un bond de {K['dec_mom']} en décembre 2025 par rapport à novembre, "
    f"en réalité saisonnier ({K['dec_yoy']} sur un an), classé *non remonté*.",
    f"**Le site 07 porte {K['wip_s07_oct26']} d'encours non facturé** contre {K['wip_firm_oct26']} pour le cabinet après 3 départs non remplacés "
    f"(environ {K['wip_excess']} de temps non facturé) ; le WIP se juge face au cabinet, car il est saisonnier.",
    f"**Taux de réalisation en hausse de {K['simpson_total']} au total alors que chaque mission baisse** ({K['simpson_lines']}) : un effet de mix "
    "vers la paie, pas un gain d'efficacité.",
    f"**{K['validation']} valeurs de référence prouvées deux fois** (SQL et tables du modèle Power BI), {K['tests']} contrôles SQL, et un score "
    f"d'attrition dont l'AUC parfaite ({K['auc_leak']}) était une fuite : score honnête {K['auc_clean']}.",
]
readme = f"""# {TITLE_FR}

**[Lire le rapport (PDF)]({PAGES_URL}/report/{PDF_NAME}) · [Ouvrir le tableau de bord interactif]({PAGES_URL}/dashboard/)**

<sub>Liens de secours dans le dépôt : [`site/report/{PDF_NAME}`](site/report/{PDF_NAME}) · [`site/dashboard/index.html`](site/dashboard/index.html)</sub>

Comment un premier data analyst, dans une association d'expertise comptable multi-sites, structure-t-il les données, définit-il les KPI
de pilotage avec la direction et la DAF, livre-t-il un Power BI fiable, trouve-t-il les vrais leviers de performance et fait-il adopter
les indicateurs par les managers, sans se laisser piéger par la saisonnalité et la qualité des données ?

- **Partie réelle (DONNÉES PUBLIQUES) :** les faits publiés par CDER (« as stated by CDER », offre d'emploi du 17 nov. 2026), ses 19 agences
  sur 6 départements, les unités comptables et les créations d'entreprises par département (SIRENE, INSEE) et le marché français de
  l'expertise comptable (Eurostat).
- **Partie simulée (SIMULÉ) :** {FICT_FR}, avec les exports désordonnés de trois outils et 8 événements cachés. Elle n'est jamais présentée
  comme CDER et n'utilise aucune donnée interne de CDER.

## Résultats clés (cabinet simulé)
""" + "\n".join(f"{i}. {r}" for i, r in enumerate(results, 1)) + f"""

![Tableau de bord, onglet Leviers de performance (données SIMULÉES)](docs/img/dashboard_drivers.png)

## Contenu, mission par mission

| Mission de l'offre | Livrable |
|---|---|
| M1 identifier, collecter, structurer | [`docs/data_inventory.md`](docs/data_inventory.md), [`docs/data_issues_log.md`](docs/data_issues_log.md), [`sql/01_staging.sql`](sql/01_staging.sql), [`sql/02_client_mapping.sql`](sql/02_client_mapping.sql) |
| M2 KPI de pilotage | [`docs/kpi_dictionary.md`](docs/kpi_dictionary.md) (15 KPI, DAX + SQL, propriétaires, seuils, pièges), [`sql/04_kpis_monthly.sql`](sql/04_kpis_monthly.sql) |
| M3 Power BI | [`powerbi/CDERCaseStudy.pbip`](powerbi/) (TMDL + PBIR, schéma en étoile, 31 mesures, RLS « Site manager », 4 pages), [`tests/dax_validation.dax`](tests/dax_validation.dax), [`excel/site_kpi_pack.xlsx`](excel/site_kpi_pack.xlsx) |
| M4 leviers de performance | [`sql/05_drivers.sql`](sql/05_drivers.sql) (WIP, mix contre taux, indexation, DSO, tri des signaux), [`docs/decision_memo.md`](docs/decision_memo.md) |
| M5 accompagner les managers | [`docs/manager_guide.md`](docs/manager_guide.md), [`docs/runbook_month_end.md`](docs/runbook_month_end.md), [`sql/06_adoption.sql`](sql/06_adoption.sql) |
| M6 valorisation de la donnée | [`docs/data_value_plan.md`](docs/data_value_plan.md) (12 mois, critères de réussite mesurables) |
| M7 donnée et IA | [`docs/ai_use_cases.md`](docs/ai_use_cases.md) (backlog noté, garde-fous, fuite démontrée par [`src/churn_leakage.py`](src/churn_leakage.py)) |

Aussi : un notebook ([`notebooks/cder_case_study.ipynb`](notebooks/cder_case_study.ipynb)) et les hypothèses ([`docs/assumptions.md`](docs/assumptions.md)).
Les documents de travail (`docs/`), le notebook et le projet Power BI sont rédigés en anglais ; le rapport, le tableau de bord et ce README sont en français.

## Méthodes
1. **Collecter** les données publiques avec respect ([`src/collect_public.py`](src/collect_public.py)) : User-Agent neutre, au plus 1 requête
   par seconde, cache disque, codes HTTP journalisés dans [`data/public/collection_log.csv`](data/public/collection_log.csv) ; aucun site bloqué réessayé.
2. **Simuler** le cabinet fictif ([`src/simulate_firm.py`](src/simulate_firm.py), graine 42) : 4 exports de production aux formats différents,
   une facturation au format français, la paie, les lettres de mission, les échéances, le référentiel clients, les RH (aucun nom), la formation,
   l'usage des rapports.
3. **Charger, nettoyer et modéliser en SQL DuckDB** ([`sql/`](sql/)) : staging, table de correspondance, faits, KPI avec fonctions de fenêtre,
   leviers, adoption, contexte public, {K['tests']} tests.
4. **Prouver** : une seconde implémentation en pandas recalcule {K['validation']} valeurs de référence à partir des tables chargées par Power BI
   ([`src/validate_model.py`](src/validate_model.py)) ; les 8 événements cachés sont retrouvés à partir des sorties ([`src/compare_truth.py`](src/compare_truth.py)).
5. **Livrer** : projet Power BI généré en TMDL/PBIR ([`tools/build_pbip.py`](tools/build_pbip.py)), classeur Excel à formules réelles avec un
   onglet Controls, tableau de bord à 5 onglets, PDF de 7 pages, documents.

**Note sur l'IA.** {AI_FR}

## Relancer
```
pip install -r requirements.txt
python run_all.py
```
`run_all.py` ne collecte que ce qui manque au cache, régénère les exports simulés, lance le SQL et ses tests, les contrôles, le projet Power BI,
le classeur Excel, les documents, le tableau de bord, le PDF et le notebook (Microsoft Edge sert à imprimer le PDF).
Power BI Desktop : ouvrir `powerbi/CDERCaseStudy.pbip`, régler le paramètre `DataFolder` sur `<votre clone>\\data\\`, actualiser, puis lancer
`tests/dax_validation.dax` dans la vue de requête DAX et comparer avec `data/output/reference_values.csv`.
Le projet a été validé sous forme de fichiers (tables du modèle + requêtes DAX) ; il n'a pas été ouvert dans Power BI Desktop pour cette étude.

## Sources et licences (lues le 29 nov. 2026)
| Source | Usage | Licence |
|---|---|---|
| [Offre d'emploi CDER]({OFFER_URL}) (publiée le 17 nov. 2026) sur son portail carrières, et cder.fr (page d'accueil, sitemap des agences) | faits « as stated by CDER », 19 agences | citée avec lien et date ; 3 requêtes au total, autorisées par robots.txt |
| SIRENE, API Recherche d'entreprises | faits juridiques de CDER ; comptages d'unités légales 69.20Z actives par département | Licence Ouverte (Etalab) ; comptages seulement, aucun nom ni ligne stockés |
| INSEE Melodi, créations d'entreprises par département | contexte du territoire ; ordre de grandeur des nouveaux clients | Licence Ouverte |
| Eurostat SBS `sbs_ovw_act`, NACE M69.2, France | contexte de marché ; ordre de grandeur de la productivité | réutilisation libre avec mention de la source (CC BY 4.0) |
| date.nager.at | jours fériés français (jours ouvrés) | API ouverte |
| BODACC | non utilisé : limité (429) jusqu'au 1er déc. 2026, non réessayé | - |

## Limites
- Aucune donnée interne de CDER : le cabinet des onglets 2 à 5 et des pages 2 à 5 est fictif ; sa taille est calée sur les chiffres publiés par
  CDER et sa productivité sur Eurostat, en ordres de grandeur.
- Le calendrier des échéances est simulé : rien ici n'est un conseil fiscal, juridique ou social, et rien ne commente les services ou les outils de CDER.
- Les évolutions publiques (créations d'entreprises, croissance du marché) sont montrées sans cause attribuée.
- Le projet Power BI n'a pas été ouvert dans Power BI Desktop ; les captures viennent du tableau de bord HTML.

---
*{FOOT_FR}*
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")

home = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE_FR}</title>
<style>
:root {{ --bg:#F4F4F2; --card:#FFFFFF; --ink:#0B0B0B; --muted:#52514E; --accent:#2A78D6; --line:#E1E0D9; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font-family:'Segoe UI', Arial, sans-serif; background:var(--bg); color:var(--ink); }}
main {{ max-width:800px; margin:0 auto; padding:56px 16px 32px; }}
h1 {{ font-size:28px; line-height:1.25; margin:0 0 12px; }}
p {{ font-size:16px; line-height:1.5; color:var(--muted); }}
.buttons {{ display:flex; gap:12px; flex-wrap:wrap; margin:28px 0; }}
a.btn {{ display:inline-block; padding:12px 20px; border-radius:8px; text-decoration:none; font-weight:600; font-size:16px; }}
a.primary {{ background:var(--accent); color:#FFFFFF; }}
a.secondary {{ background:var(--card); color:var(--accent); border:1px solid var(--line); }}
ul {{ color:var(--muted); line-height:1.6; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:14px 14px 14px 34px; }}
footer {{ margin-top:40px; font-size:13px; color:var(--muted); border-top:1px solid var(--line); padding-top:12px; }}
</style>
</head>
<body>
<main>
<h1>{TITLE_FR}</h1>
<p>Une étude de cas Power BI sur le pilotage par les KPI pour le poste de Data Analyst de CDER : des faits publics sur CDER et son territoire,
et un cabinet simulé de taille comparable (jamais CDER) pour montrer les fondations data, les KPI, le modèle Power BI, les leviers et le plan
d'adoption. Chaque visuel indique s'il montre des données publiques ou simulées.</p>
<div class="buttons">
<a class="btn primary" href="report/{PDF_NAME}">Lire le rapport (PDF)</a>
<a class="btn secondary" href="dashboard/">Ouvrir le tableau de bord interactif</a>
</div>
<ul>
""" + "\n".join(f"<li>{r.replace('**', '').replace('*non remonté*', 'non remonté')}</li>" for r in results) + f"""
</ul>
<footer>{FOOT_FR}</footer>
</main>
</body>
</html>
"""
(SITE / "index.html").write_text(home, encoding="utf-8")
(SITE / ".nojekyll").write_text("", encoding="utf-8")
print("README.md et site/index.html écrits")

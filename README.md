# CDER : un plan data de première année pour un cabinet d'expertise comptable de 19 sites, des exports dispersés aux KPI que les managers utilisent vraiment

**[Lire le rapport (PDF)](https://albt-france.github.io/cder-kpi-steering-case-study/report/cder_kpi_steering_case_study.pdf) · [Ouvrir le tableau de bord interactif](https://albt-france.github.io/cder-kpi-steering-case-study/dashboard/)**

<sub>Liens de secours dans le dépôt : [`site/report/cder_kpi_steering_case_study.pdf`](site/report/cder_kpi_steering_case_study.pdf) · [`site/dashboard/index.html`](site/dashboard/index.html)</sub>

Comment un premier data analyst, dans une association d'expertise comptable multi-sites, structure-t-il les données, définit-il les KPI
de pilotage avec la direction et la DAF, livre-t-il un Power BI fiable, trouve-t-il les vrais leviers de performance et fait-il adopter
les indicateurs par les managers, sans se laisser piéger par la saisonnalité et la qualité des données ?

- **Partie réelle (DONNÉES PUBLIQUES) :** les faits publiés par CDER (« as stated by CDER », offre d'emploi du 17 nov. 2026), ses 19 agences
  sur 6 départements, les unités comptables et les créations d'entreprises par département (SIRENE, INSEE) et le marché français de
  l'expertise comptable (Eurostat).
- **Partie simulée (SIMULÉ) :** un cabinet fictif d'expertise comptable et de conseil multi-sites, de taille comparable, avec les exports désordonnés de trois outils et 8 événements cachés. Elle n'est jamais présentée
  comme CDER et n'utilise aucune donnée interne de CDER.

## Résultats clés (cabinet simulé)
1. **8 / 8 problèmes cachés retrouvés** à partir des seules sorties, dont un bond de +38,0 % en décembre 2025 par rapport à novembre, en réalité saisonnier (+3,9 % sur un an), classé *non remonté*.
2. **Le site 07 porte 63 jours d'encours non facturé** contre 29 jours pour le cabinet après 3 départs non remplacés (environ 283 k€ de temps non facturé) ; le WIP se juge face au cabinet, car il est saisonnier.
3. **Taux de réalisation en hausse de +0,60 pt au total alors que chaque mission baisse** (-0,23 à -0,61 pt) : un effet de mix vers la paie, pas un gain d'efficacité.
4. **25 / 25 valeurs de référence prouvées deux fois** (SQL et tables du modèle Power BI), 24 / 24 contrôles SQL, et un score d'attrition dont l'AUC parfaite (1,00) était une fuite : score honnête 0,59.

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
   leviers, adoption, contexte public, 24 / 24 tests.
4. **Prouver** : une seconde implémentation en pandas recalcule 25 / 25 valeurs de référence à partir des tables chargées par Power BI
   ([`src/validate_model.py`](src/validate_model.py)) ; les 8 événements cachés sont retrouvés à partir des sorties ([`src/compare_truth.py`](src/compare_truth.py)).
5. **Livrer** : projet Power BI généré en TMDL/PBIR ([`tools/build_pbip.py`](tools/build_pbip.py)), classeur Excel à formules réelles avec un
   onglet Controls, tableau de bord à 5 onglets, PDF de 7 pages, documents.

**Note sur l'IA.** Démarche assistée par IA : j'ai utilisé Claude, principalement pour écrire des scripts plus vite. J'ai piloté le projet : j'ai défini les questions, choisi et validé les sources de données, pris les décisions analytiques et vérifié chaque résultat.

## Relancer
```
pip install -r requirements.txt
python run_all.py
```
`run_all.py` ne collecte que ce qui manque au cache, régénère les exports simulés, lance le SQL et ses tests, les contrôles, le projet Power BI,
le classeur Excel, les documents, le tableau de bord, le PDF et le notebook (Microsoft Edge sert à imprimer le PDF).
Power BI Desktop : ouvrir `powerbi/CDERCaseStudy.pbip`, régler le paramètre `DataFolder` sur `<votre clone>\data\`, actualiser, puis lancer
`tests/dax_validation.dax` dans la vue de requête DAX et comparer avec `data/output/reference_values.csv`.
Le projet a été validé sous forme de fichiers (tables du modèle + requêtes DAX) ; il n'a pas été ouvert dans Power BI Desktop pour cette étude.

## Sources et licences (lues le 29 nov. 2026)
| Source | Usage | Licence |
|---|---|---|
| [Offre d'emploi CDER](https://careers.flatchr.io/company/cder/vacancy/5qorw9wyerodyelr-data-analyst-h-f) (publiée le 17 nov. 2026) sur son portail carrières, et cder.fr (page d'accueil, sitemap des agences) | faits « as stated by CDER », 19 agences | citée avec lien et date ; 3 requêtes au total, autorisées par robots.txt |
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
*Étude de cas indépendante fondée sur des données publiques · non affiliée à CDER ni approuvée par CDER*

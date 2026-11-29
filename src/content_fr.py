"""Contenus qualitatifs en français pour le PDF, le tableau de bord et le README (mêmes informations que content.py)."""
from __future__ import annotations

from content import OFFER  # noqa: F401  (lien de l'offre, source datée)

CDER_FACTS = [
    "Fondé en 1956 ; association à mission (as stated by CDER)",
    "Plus de 700 collaborateurs, 19 sites, 8 000 chefs d'entreprise accompagnés (as stated by CDER)",
    "Environ 400 actions de formation et 20 000 heures de formation par an (as stated by CDER)",
    "Signataire du PaQte en mars 2024 (as stated by CDER)",
]
SIRENE_FACTS = ("SIRENE : association déclarée (nature juridique 9220), NAF 69.20Z (activités comptables), tranche 500 à 999 salariés, "
                "20 établissements ouverts, ETI, ESS, siège 51000 Châlons-en-Champagne")
MISSIONS = [
    ("M1", "Identifier, collecter et structurer les données utiles aux métiers", "p. 2"),
    ("M2", "Concevoir et faire évoluer les KPI de pilotage", "p. 2"),
    ("M3", "Développer les tableaux de bord sous Power BI", "p. 3"),
    ("M4", "Analyser les données et mettre en évidence les leviers de performance", "p. 4"),
    ("M5", "Accompagner les managers dans la lecture et l'exploitation des indicateurs", "p. 5"),
    ("M6", "Participer à la valorisation de la donnée dans l'entreprise", "p. 5"),
    ("M7", "Contribuer aux réflexions sur les nouveaux usages de la donnée et de l'IA", "p. 5"),
]
SOURCES = [
    ("Offre d'emploi (portail carrières de CDER)", "faits « as stated by CDER »", "lue le 29 nov. 2026"),
    ("cder.fr : page d'accueil et sitemap des agences", "secteurs servis, 19 agences (robots.txt l'autorise ; 2 requêtes)", "29 nov. 2026"),
    ("SIRENE, API Recherche d'entreprises", "Licence Ouverte (Etalab) ; comptages seulement, aucun nom ni ligne stockés", "29 nov. 2026"),
    ("Eurostat SBS sbs_ovw_act, NACE M69.2, France", "réutilisation libre avec mention de la source (CC BY 4.0)", "29 nov. 2026"),
    ("INSEE Melodi, créations d'entreprises par département", "Licence Ouverte (INSEE)", "29 nov. 2026"),
    ("Jours fériés, date.nager.at", "API ouverte (jours ouvrés)", "29 nov. 2026"),
    ("BODACC (procédures collectives)", "limitée (429) jusqu'au 1er déc. 2026 : source optionnelle, non réessayée", "29 nov. 2026"),
]
INVENTORY = [
    ("Production et temps", "production_export_[a-d].xlsx", "Direction de la production", "Mensuelle (mois clos le 10)", "client x mission x mois",
     "4 formats (noms, codes de site, mois, virgules décimales) ; 310 clients ré-identifiés après une fusion de bases ; 8 % des heures saisies après le 5",
     "Connecteur Dossier + une fonction par format ; mois clos le 10"),
    ("Facturation", "billing_export.csv", "DAF", "Quotidienne", "n° de facture",
     "séparateur ';', virgule décimale, jj/mm/aaaa, en-têtes français, chaînes vides", "Csv.Document, culture fr-FR"),
    ("Paie", "payroll_activity.csv", "Responsable paie", "Mensuelle", "client x mois", "aucun bloquant", "Csv.Document"),
    ("Lettres de mission", "engagements.csv", "Directeurs de site", "Annuelle (janvier)", "n° de lettre",
     "indexation de janvier 2026 absente pour l'agriculture sur 4 sites", "Csv.Document"),
    ("Échéances fiscales", "deadlines.csv", "Direction de la production", "Hebdomadaire", "client x échéance x exercice",
     "clôtures non calendaires pour une partie des clients agricoles", "Csv.Document"),
    ("Référentiel clients", "clients.csv", "Service clients", "Quotidienne", "n° client",
     "termination_reason rempli seulement après le départ (jamais en entrée d'un modèle)", "Csv.Document"),
    ("RH", "staff.csv", "RH", "Mensuelle", "n° salarié (aucun nom)", "publié seulement pour des groupes de 5 personnes ou plus", "Csv.Document, agrégé en amont"),
    ("Formation", "training.csv", "RH / formation", "Mensuelle", "action x salarié", "aucun bloquant", "Csv.Document"),
    ("Usage des rapports", "report_usage.csv", "Data analyst", "Hebdomadaire", "manager x rapport x semaine", "semaines sans vue absentes : grille reconstruite", "Csv.Document"),
]
# KPI : nom, définition, seuil, piège (le nom de la mesure DAX reste celui du modèle Power BI, en anglais)
KPIS = [
    ("Honoraires facturés", "Honoraires HT facturés, par date de facture", "-", "Saisonniers (printemps, décembre) : comparer en cumul 12 mois"),
    ("Croissance cumul 12 mois", "12 mois glissants contre les 12 mois précédents", "< 0 % pendant 3 mois : revue", "Exige 24 mois d'historique"),
    ("Heures", "Heures saisies dans l'outil de production", "-", "~8 % manquent avant le 10 : mois clos le 10"),
    ("Taux de réalisation", "Honoraires facturés / valeur des temps facturés", "< 85 % : orange", "Effet de mix : lire par mission ET au total"),
    ("Encours non facturé (WIP)", "Valeur des temps saisis et non facturés en fin de mois", "-", "Stock : ne jamais additionner des mois"),
    ("Jours de WIP", "WIP / valeur des temps par jour sur 3 mois", "> 35 et > 1,6 x le cabinet : alerte", "Saisonnier : comparer au cabinet ou à l'an passé"),
    ("Créances ouvertes", "Factures non réglées en fin de mois", "-", "Stock"),
    ("Part échue", "Créances au-delà de l'échéance à 30 jours / créances ouvertes", "> 25 % : orange", "Même règle d'échéance dans tous les outils"),
    ("DSO", "Créances / honoraires facturés des 3 derniers mois x jours", "> 45 j ou +10 j sur un an : alerte", "Les factures de décembre gonflent le dénominateur au T1"),
    ("Échéances à temps", "Échéances tenues à la date ou avant / échéances dues", "< 90 % : orange", "Calendrier simulé, pas un énoncé des obligations légales"),
    ("Clients actifs", "Clients avec une lettre de mission active en fin de mois", "-", "Compter seulement après la table de correspondance"),
    ("Rétention 12 mois", "1 - clients perdus sur 12 mois / clients actifs 12 mois plus tôt", "< 93 % : revue", "Les doubles identifiants faussent pertes et gains"),
    ("Heures par ETP de production", "Heures mensuelles saisies par ETP de production", "> 140 h : alerte charge", "RH affichées seulement pour des groupes de 5 ou plus"),
    ("Heures de formation par ETP", "Heures de formation / ETP moyen", "-", "Groupes de 5 ou plus"),
    ("Taux d'adoption", "Semaines-managers avec au moins une vue / semaines-managers depuis le lancement", "< 40 % après 8 semaines : accompagner",
     "Une vue n'est pas une décision : l'associer à un rituel de revue"),
]
ROADMAP = [
    ("Mois 1-3", "Fondations", "Inventaire validé par chaque propriétaire ; table de correspondance des clients ; mois clos le 10 ; contrôles automatiques à chaque actualisation",
     "100 % des KPI définis avec un propriétaire ; tous les contrôles passent avant chaque actualisation"),
    ("Mois 3-6", "Rapports DG et DAF", "Pages Executive et Billing & receivables ; revue mensuelle de pilotage avec la DAF",
     "Pack mensuel publié le 12 ; honoraires rapprochés du grand livre à 0,5 % près"),
    ("Mois 6-9", "Rapports des sites", "Pages Site performance et Deadlines & workload avec sécurité au niveau des lignes ; une session d'accompagnement par zone",
     ">= 70 % des managers ouvrent leur rapport chaque semaine ; 3 décisions par trimestre tracées jusqu'à un indicateur"),
    ("Mois 9-12", "Autonomie des managers", "Glossaire, formations courtes, libre-service sur le modèle certifié ; premier pilote data/IA issu du backlog",
     ">= 80 % des managers formés ; 2 pilotes avec une valeur mesurée"),
]
AI_CASES = [
    ("Prévision de charge des échéances", 5, 4, 1, "échéances, lettres de mission, historique des temps", "Référence saisonnière par site et par semaine (statistiques) ; anticiper les pics"),
    ("Détection d'anomalies sur les temps", 4, 5, 1, "temps de production", "Score z robuste par rapport à l'historique du client ; saisies manquantes, tardives ou en double"),
    ("Alerte précoce sur les retards de paiement", 4, 4, 1, "factures, règlements", "Règle : DSO d'un segment +10 jours sur un an, ou client qui paie plus tard que son propre historique"),
    ("Contrôle de l'indexation des honoraires", 4, 5, 1, "lettres de mission", "Règle : honoraires vs année précédente par site et segment (a trouvé l'indexation 2026 manquante)"),
    ("Score de risque d'attrition", 4, 3, 2, "référentiel clients, factures, échéances",
     "Régression logistique ; fuite trouvée et retirée (AUC 1,00 -> 0,59) : liste d'appels pour les managers, aucune décision automatique"),
    ("Tri des pièces justificatives", 5, 3, 3, "métadonnées des documents",
     "Partir des fonctions des logiciels comptables existants ; tout outil d'IA générative seulement après une revue confidentialité et secret professionnel"),
    ("Aide à la rédaction des commentaires de reporting", 3, 4, 3, "valeurs des KPI seulement (aucune donnée client)",
     "Modèles alimentés par les mesures d'abord ; assistants d'IA ensuite, avec validation humaine de chaque texte"),
]
GUARDRAILS = [
    "Confidentialité des données clients et secret professionnel : aucune donnée client envoyée à un outil sans revue par les responsables conformité et protection des données",
    "Principes du RGPD : minimisation, finalité déclarée, durées de conservation, accès par rôle (sécurité au niveau des lignes)",
    "Validation humaine de tout résultat utilisé auprès d'un client ou concernant un salarié ; aucune décision automatique",
    "Chaque modèle documenté (données, variables, fuites connues, métriques) et suivi après sa mise en service",
    "Ce backlog est une liste de travail pour discussion, pas un avis juridique : les équipes juridique et conformité décident",
]
TESTS_FR = {
    "K1": "n° de facture unique", "K2": "clé du référentiel clients unique", "K3": "une facture d'avancement par ligne de temps",
    "K4": "chaque libellé de mission reconnu", "K5": "chaque code de site normalisé",
    "D1": "aucun identifiant de production hors référentiel après correspondance", "D2": "correspondance un pour un",
    "D3": "total des temps inchangé par la correspondance", "T1": "facturé dans le modèle = somme des factures (à oct. 2026)",
    "T2": "heures du modèle = heures des exports", "T3": "chaque facture rattachée au référentiel clients", "T4": "34 mois dans le calendrier",
    "H1": "aucun groupe RH publié sous 5 personnes", "H2": "chaque site compte 5 salariés ou plus (table RH par site)",
    "B1": "réalisation entre 70 % et 120 % (12 mois glissants)", "B2": "DSO entre 20 et 90 jours", "B3": "jours de WIP entre 5 et 120 (chaque site)",
    "B4": "échéances à temps entre 50 % et 100 %", "B5": "aucun montant négatif", "B6": "7 000 à 9 000 clients actifs chaque mois",
    "P1": "19 agences CDER sur 6 départements", "P2": "nombre du sitemap = table de référence",
    "E2": "pic de décembre classé « non remonté »", "E1": "seul le site prévu signalé pour le WIP",
}
SIGNALS_FR = {
    "WIP build-up": ("Accumulation de WIP", "jours de WIP > 35 et > 1,6 x le cabinet le même mois, 2 mois ou plus"),
    "December billing peak": ("Pic de facturation de décembre", "+20 % sur un mois mais croissance sur un an et en cumul 12 mois dans ±15 % = facturation saisonnière de fin d'exercice"),
    "Duplicate client IDs": ("Doubles identifiants clients", "les notes de production citent un ancien identifiant : faire la correspondance avant de compter ou de joindre la facturation"),
    "Realisation mix effect": ("Effet de mix sur la réalisation", "total en hausse alors que chaque mission baisse = effet de mix (Simpson), pas un gain d'efficacité"),
    "Fee indexation not applied": ("Indexation des honoraires non appliquée", "variation médiane 2026 < 1 % pour un site x segment alors que le cabinet applique ~3 %"),
    "DSO increase": ("Hausse du DSO", "DSO +10 jours ou plus par rapport au même mois de l'an passé"),
    "Low report adoption": ("Faible adoption d'un rapport", "adoption < 40 % dans les 10 semaines suivant le lancement ; vues hebdomadaires multipliées après l'accompagnement"),
}
CLASS_FR = {"escalate": "à remonter", "not escalated": "non remonté", "data fix": "correction de données", "explain": "à expliquer"}
CHECKS_FR = {"Distinct client IDs (production + billing)": "Identifiants clients distincts (production + facturation)",
             "Production IDs not in the client master": "Identifiants de production absents du référentiel",
             "Clients with two IDs (mapping rows)": "Clients sous deux identifiants (lignes de correspondance)"}

"""Shared qualitative content (sources, inventory, KPI dictionary, roadmap, AI backlog) used by the docs, the PDF and the
dashboard, so that every deliverable says the same thing. Numbers come from data/output/key_numbers.json.
"""
from __future__ import annotations

OFFER = "https://careers.flatchr.io/company/cder/vacancy/5qorw9wyerodyelr-data-analyst-h-f"

# CDER facts, as stated by CDER in the job offer published on 17 Nov 2026 (read 29 Nov 2026)
CDER_FACTS = [
    "Founded in 1956; an association with a mission (as stated by CDER)",
    "More than 700 staff, 19 sites, 8,000 business owners supported (as stated by CDER)",
    "About 400 training actions and 20,000 training hours a year (as stated by CDER)",
    "Signed the PaQte in March 2024 (as stated by CDER)",
]
SIRENE_FACTS = "SIRENE: declared association (legal form 9220), NAF 69.20Z (accounting), headcount band 500-999, 20 open establishments, ETI, ESS, head office 51000 Châlons-en-Champagne"
MISSIONS = [
    ("M1", "Identify, collect and structure the data the business needs", "p. 2"),
    ("M2", "Design and evolve steering KPIs", "p. 2"),
    ("M3", "Build the Power BI dashboards", "p. 3"),
    ("M4", "Analyse the data and surface performance levers", "p. 4"),
    ("M5", "Help managers read and use the indicators", "p. 5"),
    ("M6", "Take part in creating value from data across the company", "p. 5"),
    ("M7", "Contribute to new uses of data and AI", "p. 5"),
]

SOURCES = [
    ("Job offer (CDER careers portal)", OFFER, "facts as stated by CDER", "read 29 Nov 2026"),
    ("cder.fr home page and agency sitemap", "https://www.cder.fr/agence-sitemap.xml", "sectors served, 19 agencies (robots.txt allows; 2 requests)", "29 Nov 2026"),
    ("SIRENE, Recherche d'entreprises API", "https://recherche-entreprises.api.gouv.fr", "Licence Ouverte (Etalab); counts only, no rows or names stored", "29 Nov 2026"),
    ("Eurostat SBS sbs_ovw_act, NACE M69.2, France", "https://ec.europa.eu/eurostat", "free reuse with source (CC BY 4.0)", "29 Nov 2026"),
    ("INSEE Melodi, business creations by department", "https://api.insee.fr/melodi", "Licence Ouverte (INSEE)", "29 Nov 2026"),
    ("Public holidays, date.nager.at", "https://date.nager.at", "open API (working days)", "29 Nov 2026"),
    ("BODACC (collective proceedings)", "bodacc-datadila.opendatasoft.com", "rate-limited (429) until 1 Dec 2026: optional source, not retried", "29 Nov 2026"),
]

# M1: data inventory of the simulated firm (owners are roles, not people)
INVENTORY = [
    ("Production & time", "production_export_[a-d].xlsx", "Production director", "Monthly (closed on the 10th)", "client x service x month",
     "4 layouts (names, site codes, month formats, decimal commas); 310 clients re-keyed after a database merge; 8 % of hours entered after the 5th",
     "Folder connector + one function per layout; month closed on the 10th"),
    ("Billing", "billing_export.csv", "Finance (CFO office)", "Daily", "invoice number",
     "';' separator, decimal comma, dd/mm/yyyy, French headers, empty strings", "Csv.Document, fr-FR culture"),
    ("Payroll activity", "payroll_activity.csv", "Payroll manager", "Monthly", "client x month", "none blocking", "Csv.Document"),
    ("Engagement letters", "engagements.csv", "Site managers", "Yearly (January)", "engagement id",
     "January 2026 fee indexation missing for Farming at 4 sites", "Csv.Document"),
    ("Filing deadlines", "deadlines.csv", "Production director", "Weekly", "client x deadline x fiscal year",
     "non-calendar year ends for part of the farm clients", "Csv.Document"),
    ("Client master", "clients.csv", "Client service", "Daily", "client id",
     "termination_reason filled only after a client leaves (never a model input)", "Csv.Document"),
    ("HR", "staff.csv", "HR", "Monthly", "employee id (no names)", "published only for groups of 5 or more", "Csv.Document, aggregated upstream"),
    ("Training", "training.csv", "HR / training", "Monthly", "action x employee", "none blocking", "Csv.Document"),
    ("Report usage", "report_usage.csv", "Data analyst", "Weekly", "manager x report x week", "weeks without views absent: grid rebuilt", "Csv.Document"),
]

# M2: KPI dictionary (DAX measure names = tools/build_pbip.py; SQL = sql/04_kpis_monthly.sql)
KPIS = [
    ("Billed fees", "Fees invoiced excl. VAT by invoice date", "SUM ( Production[Billed] )", "SUM(billed)", "site x segment x service x month",
     "CFO", "-", "Seasonal (spring, December): never compare two months, use R12"),
    ("Billed fees R12 YoY %", "Rolling 12 months vs the 12 months before", "DIVIDE ( [Billed fees R12] - [Billed fees R12 PY], [Billed fees R12 PY] )",
     "SUM OVER 12 ROWS / LAG 12 - 1", "month", "CFO", "< 0 % for 3 months: review", "Needs 24 months of history"),
    ("Hours", "Hours recorded in the production tool", "SUM ( Production[Hours] )", "SUM(hours)", "client x service x month", "Production director",
     "-", "About 8 % missing before the 10th: month closed on the 10th"),
    ("Realisation %", "Billed fees / time value of the billed time", "DIVIDE ( [Billed fees], [Billed time value] )", "SUM(billed)/SUM(billed_tv)",
     "invoice month", "CFO + site managers", "< 85 %: amber", "Mix effect: read by service line AND in total"),
    ("Unbilled WIP", "Time value recorded and not invoiced at month end", "snapshot of Production[WIP] at the last month", "time records with no invoice by month end",
     "month end", "Site managers", "-", "Snapshot: never sum across months"),
    ("WIP days", "WIP / average daily time value of the last 3 months", "DIVIDE ( wip, DIVIDE ( tv_3m, days_3m ) )", "wip / (tv_3m / days_3m)",
     "month end", "Site managers", "> 35 and > 1.6x the firm: escalate", "Seasonal: compare with the firm or last year"),
    ("Open receivables", "Invoices not paid at month end", "snapshot of Receivables[OpenAR]", "invoice_date <= month end < paid_date",
     "month end", "CFO (credit control)", "-", "Snapshot"),
    ("Overdue %", "Open receivables past the 30-day due date / open receivables", "DIVIDE ( [Overdue receivables], [Open receivables] )",
     "overdue / open", "month end", "CFO (credit control)", "> 25 %: amber", "Due-date rule must be the same in every tool"),
    ("DSO", "Open receivables / billed fees of the last 3 months x days", "DIVIDE ( ar, b_3m ) * days_3m", "open_ar / billed_3m * days_3m",
     "month end", "CFO", "> 45 days or +10 days YoY: escalate", "December invoices lift the denominator in Q1"),
    ("On time %", "Deadlines completed on or before the due date / due", "DIVIDE ( [Deadlines on time], [Deadlines due] )", "on_time / due",
     "due month", "Production director", "< 90 %: amber", "Simulated calendar, not a statement of legal deadlines"),
    ("Active clients", "Clients with an active engagement at month end", "snapshot of Clients[ActiveClients]", "start <= month end < end",
     "month end", "Client service", "-", "Count after the ID mapping only"),
    ("Retention 12m %", "1 - clients lost in 12 months / clients active 12 months earlier", "1 - DIVIDE ( lost_12m, active_12m_ago )",
     "1 - lost_r12 / active_12m_ago", "month", "Direction", "< 93 %: review", "Duplicated IDs fake both losses and gains"),
    ("Hours per production FTE", "Monthly hours recorded per production FTE", "DIVIDE ( [Hours], SUM ( Staff[ProductionFTE] ) )", "hours / production_fte",
     "site x month", "Site managers", "> 140 h: workload alert", "HR shown only for groups of 5 or more"),
    ("Training hours per FTE", "Training hours / average FTE", "DIVIDE ( SUM ( Staff[TrainingHours] ), avg FTE )", "training / avg fte",
     "site x year", "HR", "-", "Group size >= 5"),
    ("Adoption %", "Manager-weeks with at least one report view / manager-weeks since launch", "DIVIDE ( SUM ( Usage[ActiveManagers] ), SUM ( Usage[Managers] ) )",
     "active / managers", "zone x report x week", "Data analyst", "< 40 % after 8 weeks: coach", "Views are not decisions: pair with a review ritual"),
]

ROADMAP = [
    ("Months 1-3", "Foundations", "Inventory signed by each data owner; client ID mapping; month closed on the 10th; automated checks on every refresh",
     "100 % of KPIs defined with an owner; all checks pass before each refresh"),
    ("Months 3-6", "Direction & CFO reports", "Executive and Billing & receivables pages; monthly steering review with the CFO office",
     "Monthly pack out by the 12th; fees reconcile with the ledger within 0.5 %"),
    ("Months 6-9", "Site reports", "Site performance and Deadlines & workload pages with row-level security; one coaching session per zone",
     ">= 70 % of managers open their report each week; 3 decisions a quarter traced to an indicator"),
    ("Months 9-12", "Manager autonomy", "Glossary, short trainings, self-service on the certified model; first data/AI pilot from the backlog",
     ">= 80 % of managers trained; 2 pilots with measured value"),
]

# M7: AI and data use cases, scored 1-5 (risk: 5 = highest). No LLM is called in this study.
AI_CASES = [
    ("Deadline workload forecast", 5, 4, 1, "deadlines, engagements, time history", "Seasonal baseline by site and week (statistics); staff the peaks early"),
    ("Time-entry anomaly detection", 4, 5, 1, "production time", "Robust z-score vs each client's history; flags missing, late or duplicated entries"),
    ("Payment-delay early warning", 4, 4, 1, "invoices, payments", "Rule: segment DSO +10 days YoY or a client paying later than its own history"),
    ("Fee indexation check", 4, 5, 1, "engagement letters", "Rule: fee vs last year by site and segment (found the missing 2026 indexation)"),
    ("Client churn-risk score", 4, 3, 2, "client master, invoices, deadlines",
     "Logistic regression; leakage found and removed (AUC 1.00 -> 0.59): ranked call list for managers, no automated decision"),
    ("Supporting-document triage", 5, 3, 3, "document metadata",
     "Start with the features of existing accounting software; any generative AI tool only after a confidentiality and professional-secrecy review"),
    ("Drafting help for report commentary", 3, 4, 3, "KPI values only (no client data)",
     "Templates filled from measures first; AI assistants later, with human validation of every text"),
]
GUARDRAILS = [
    "Client data stays confidential: professional secrecy applies; no client data sent to a tool without a review by the firm's compliance and data-protection owners",
    "GDPR principles: minimisation, stated purpose, retention limits, access by role (row-level security)",
    "Human validation of every output used with a client or about an employee; no automated decision",
    "Each model documented (data, features, known leaks, metrics) and monitored after launch",
    "This backlog is a working list for discussion, not legal advice: the firm's legal and compliance teams decide",
]

# Data and AI use cases (M7)

> **SIMULATED** — everything below describes a fictional multi-site accounting and advisory firm of similar scale, not CDER. Site names are codes (Site 01-19).

A scored backlog for discussion with the direction. **No LLM is called in this study**: the prototypes use rules and
statistics. Scores 1-5 (risk: 5 = highest).

| Use case | Value | Feasibility | Risk | Data needed | Approach |
|---|---|---|---|---|---|
| Deadline workload forecast | 5 | 4 | 1 | deadlines, engagements, time history | Seasonal baseline by site and week (statistics); staff the peaks early |
| Time-entry anomaly detection | 4 | 5 | 1 | production time | Robust z-score vs each client's history; flags missing, late or duplicated entries |
| Payment-delay early warning | 4 | 4 | 1 | invoices, payments | Rule: segment DSO +10 days YoY or a client paying later than its own history |
| Fee indexation check | 4 | 5 | 1 | engagement letters | Rule: fee vs last year by site and segment (found the missing 2026 indexation) |
| Client churn-risk score | 4 | 3 | 2 | client master, invoices, deadlines | Logistic regression; leakage found and removed (AUC 1.00 -> 0.60): ranked call list for managers, no automated decision |
| Supporting-document triage | 5 | 3 | 3 | document metadata | Start with the features of existing accounting software; any generative AI tool only after a confidentiality and professional-secrecy review |
| Drafting help for report commentary | 3 | 4 | 3 | KPI values only (no client data) | Templates filled from measures first; AI assistants later, with human validation of every text |

## The churn score and its leak (demonstrated)
A logistic regression on client features at a 31 Oct 2025 snapshot, target = client left between Nov 2025 and Oct 2026
(`src/churn_leakage.py`, features from `sql/05_drivers.sql`):
- with `termination_reason` (from today's client master): **AUC 1.00**, which looks perfect because the field is
  filled only after a client leaves (target leakage);
- without it: **AUC 0.59**, modest: usable at most as a ranked call list for managers, never as an automatic decision.

Lesson for any model: list for each feature *when* it is known; anything recorded after the outcome is excluded.

## Guardrails
- Client data stays confidential: professional secrecy applies; no client data sent to a tool without a review by the firm's compliance and data-protection owners
- GDPR principles: minimisation, stated purpose, retention limits, access by role (row-level security)
- Human validation of every output used with a client or about an employee; no automated decision
- Each model documented (data, features, known leaks, metrics) and monitored after launch
- This backlog is a working list for discussion, not legal advice: the firm's legal and compliance teams decide

---
*Independent case study based on public data · not affiliated with or endorsed by CDER*

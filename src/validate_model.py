"""Second implementation: recompute every reference value from the Power BI model tables (data/sim/*.csv) with pandas,
following the DAX measure definitions in tools/build_pbip.py (filters, DATESINPERIOD windows, month-end snapshots),
and compare with the SQL reference values (data/output/reference_values.csv). Tolerance 0.01 (amounts) / 1e-6 (ratios).
Writes data/output/validation.csv. Run: python src/validate_model.py
"""
from __future__ import annotations

import sys

import pandas as pd

from common import OUT, SIM

P = pd.read_csv(SIM / "Production.csv", parse_dates=["MonthStart"])
R = pd.read_csv(SIM / "Receivables.csv", parse_dates=["MonthStart"])
D = pd.read_csv(SIM / "Deadlines.csv", parse_dates=["MonthStart"])
C = pd.read_csv(SIM / "Clients.csv", parse_dates=["MonthStart"])
S = pd.read_csv(SIM / "Staff.csv", parse_dates=["MonthStart"])
U = pd.read_csv(SIM / "Usage.csv", parse_dates=["WeekStart"])
SITE = pd.read_csv(SIM / "Site.csv")
ref = pd.read_csv(OUT / "reference_values.csv").set_index("kpi_id")


def months(end: str, n: int) -> pd.DatetimeIndex:
    """DATESINPERIOD('Date'[Date], <last day of end>, -n, MONTH) expressed as month starts."""
    return pd.date_range(end=pd.Timestamp(end), periods=n, freq="MS")


def days(ms: pd.DatetimeIndex) -> int:
    return int(sum(m.days_in_month for m in ms))


def yr(df, y, col="MonthStart", upto=12):
    return df[(df[col].dt.year == y) & (df[col].dt.month <= upto)]


def wip_days(end, site=None):
    p = P if site is None else P[P.Site == site]
    m3 = months(end, 3)
    return p[p.MonthStart == pd.Timestamp(end)].WIP.sum() / (p[p.MonthStart.isin(m3)].TimeValue.sum() / days(m3))


def dso(end, seg=None):
    p, r = (P, R) if seg is None else (P[P.Segment == seg], R[R.Segment == seg])
    m3 = months(end, 3)
    return r[r.MonthStart == pd.Timestamp(end)].OpenAR.sum() / p[p.MonthStart.isin(m3)].Billed.sum() * days(m3)


def r12(end):
    return P[P.MonthStart.isin(months(end, 12))].Billed.sum()


def adopt(a, b):
    u = U.merge(SITE[["Site", "Zone"]], on="Site")
    u = u[(u.Zone == "Zone C") & (u.Report == "Site performance") & u.WeekStart.between(a, b)]
    return u.ActiveManagers.sum() / u.Managers.sum()


s25 = yr(S, 2025)
mine = {
    "BILLED_2025": yr(P, 2025).Billed.sum(), "HOURS_2025": yr(P, 2025).Hours.sum(), "TV_2025": yr(P, 2025).TimeValue.sum(),
    "REAL_2025": yr(P, 2025).Billed.sum() / yr(P, 2025).BilledTimeValue.sum(),
    "REAL_YTD25": yr(P, 2025, upto=10).Billed.sum() / yr(P, 2025, upto=10).BilledTimeValue.sum(),
    "REAL_YTD26": yr(P, 2026).Billed.sum() / yr(P, 2026).BilledTimeValue.sum(),
    "BILLED_R12_OCT26": r12("2026-10-01"), "BILLED_R12_YOY_OCT26": r12("2026-10-01") / r12("2025-10-01") - 1,
    "BILLED_MOM_DEC25": P[P.MonthStart == "2025-12-01"].Billed.sum() / P[P.MonthStart == "2025-11-01"].Billed.sum() - 1,
    "BILLED_YOY_DEC25": P[P.MonthStart == "2025-12-01"].Billed.sum() / P[P.MonthStart == "2024-12-01"].Billed.sum() - 1,
    "WIP_OCT26": P[P.MonthStart == "2026-10-01"].WIP.sum(), "WIP_DAYS_OCT26": wip_days("2026-10-01"),
    "WIP_DAYS_S07_FEB26": wip_days("2026-02-01", "Site 07"), "WIP_DAYS_S07_JUN26": wip_days("2026-06-01", "Site 07"),
    "AR_OCT26": R[R.MonthStart == "2026-10-01"].OpenAR.sum(),
    "OVERDUE_PCT_OCT26": R[R.MonthStart == "2026-10-01"].OverdueAR.sum() / R[R.MonthStart == "2026-10-01"].OpenAR.sum(),
    "DSO_OCT26": dso("2026-10-01"), "DSO_WINE_OCT26": dso("2026-10-01", "Winegrowing"),
    "ONTIME_YTD26": yr(D, 2026).OnTime.sum() / yr(D, 2026).Due.sum(),
    "ACTIVE_OCT26": C[C.MonthStart == "2026-10-01"].ActiveClients.sum(),
    "RETENTION_OCT26": 1 - C[C.MonthStart.isin(months("2026-10-01", 12))].LostClients.sum() / C[C.MonthStart == "2025-10-01"].ActiveClients.sum(),
    "HOURS_PER_FTE_2025": yr(P, 2025).Hours.sum() / s25.ProductionFTE.sum(),
    "TRAINING_PER_FTE_2025": s25.TrainingHours.sum() / (s25.FTE.sum() / s25.MonthStart.nunique()),
    "ADOPT_SP_ZC_PRE": adopt("2026-03-02", "2026-05-04"), "ADOPT_SP_ZC_POST": adopt("2026-05-18", "2026-07-20"),
}
rows = []
for k, v in mine.items():
    r = ref.loc[k, "value"]
    tol = 0.01 if abs(r) > 10 else 1e-6
    rows.append({"kpi_id": k, "measure": ref.loc[k, "measure"], "context": ref.loc[k, "context"], "sql": r, "pandas": v,
                 "abs_diff": abs(v - r), "match": abs(v - r) <= tol})
out = pd.DataFrame(rows)
out.to_csv(OUT / "validation.csv", index=False)
print(f"validation: {out.match.sum()} / {len(out)} reference values reproduced from the model tables")
for r in out[~out.match].itertuples():
    print("  MISMATCH", r.kpi_id, r.sql, r.pandas)
sys.exit(0 if out.match.all() and len(out) == len(ref) else 1)

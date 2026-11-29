"""One place for every number quoted in the README, the PDF, the dashboard and the docs: data/output/key_numbers.json.
Run: python src/key_numbers.py
"""
from __future__ import annotations

import pandas as pd

import json
import re

from common import OUT, PUBLIC, save_key_numbers

o = lambda n, **kw: pd.read_csv(OUT / f"{n}.csv", **kw)  # noqa: E731
ref = o("reference_values").set_index("kpi_id")["value"]
k = o("kpi_site_month", parse_dates=["month_start"])
simp = o("simpson").set_index("service")
leak = o("churn_leakage")
coach = o("adoption_coaching").set_index("zone")
gap = o("indexation_gap").iloc[0]
dso = o("dso_segment", parse_dates=["month_start"])
tests = o("tests")
val = o("validation")
truth = o("truth_check")
dept = o("public_dept", dtype={"dept": str})
eu = o("public_eurostat").set_index("year")
units = pd.read_csv(PUBLIC / "sirene_accounting_units.csv", dtype={"dept": str}).set_index("dept")["accounting_units_69_20Z"]
tr = o("training_year").set_index("yr")
mc = o("month_close", parse_dates=["month_start"]).set_index("month_start")

firm = k[k.site == "All sites"].set_index("month_start")
s07 = k[k.site == "Site 07"].set_index("month_start")
m = lambda s: pd.Timestamp(s)  # noqa: E731
excess_wip = s07.loc[m("2026-10-01"), "wip"] - firm.loc[m("2026-10-01"), "wip_days"] * s07.loc[m("2026-10-01"), "tv_3m"] / s07.loc[m("2026-10-01"), "days_3m"]
wine = dso[dso.segment == "Winegrowing"].set_index("month_start")
wine_py = wine.loc[m("2025-10-01"), "dso"]
wine_cash = (wine.loc[m("2026-10-01"), "dso"] - firm.loc[m("2026-10-01"), "dso"]) * wine.loc[m("2026-08-01"):m("2026-10-01"), "billed"].sum() / 92
pct = lambda v, d=1: f"{v * 100:+.{d}f} %"  # noqa: E731
eur_m = lambda v: f"€{v / 1e6:.1f} M"  # noqa: E731
eur_k = lambda v: f"€{v / 1e3:,.0f} k"  # noqa: E731

K = {
    "events": f"{int(truth.found.sum())} / {len(truth)}",
    "tests": f"{int(tests.passed.sum())} / {len(tests)}",
    "validation": f"{int(val.match.sum())} / {len(val)}",
    # E2 December
    "dec_mom": pct(ref["BILLED_MOM_DEC25"]), "dec_yoy": pct(ref["BILLED_YOY_DEC25"]),
    "dec_r12": pct(firm.loc[m("2025-12-01"), "billed_r12_yoy"]),
    "r12_yoy_oct26": pct(ref["BILLED_R12_YOY_OCT26"]), "r12_oct26": eur_m(ref["BILLED_R12_OCT26"]),
    "billed_2025": eur_m(ref["BILLED_2025"]),
    # E1 WIP
    "wip_s07_mar26": f"{s07.loc[m('2026-03-01'), 'wip_days']:.0f} days", "wip_firm_mar26": f"{firm.loc[m('2026-03-01'), 'wip_days']:.0f} days",
    "wip_s07_jun26": f"{ref['WIP_DAYS_S07_JUN26']:.0f} days", "wip_firm_jun26": f"{firm.loc[m('2026-06-01'), 'wip_days']:.0f} days",
    "wip_s07_jun25": f"{s07.loc[m('2025-06-01'), 'wip_days']:.0f} days",
    "wip_s07_oct26": f"{s07.loc[m('2026-10-01'), 'wip_days']:.0f} days", "wip_firm_oct26": f"{ref['WIP_DAYS_OCT26']:.0f} days",
    "wip_excess": eur_k(excess_wip),
    # E3 duplicates
    "dup_clients": f"{int(o('client_ids').set_index('check_name').loc['Clients with two IDs (mapping rows)', 'before_mapping'])}",
    # E4 Simpson
    "real_ytd25": f"{ref['REAL_YTD25'] * 100:.1f} %", "real_ytd26": f"{ref['REAL_YTD26'] * 100:.1f} %",
    "simpson_total": f"{simp.loc['Total', 'delta'] * 100:+.2f} pt",
    "simpson_lines": f"{simp.drop('Total').delta.max() * 100:+.2f} to {simp.drop('Total').delta.min() * 100:+.2f} pt",
    "pay_share": f"{simp.loc['PAY', 'share_2025'] * 100:.1f} % to {simp.loc['PAY', 'share_2026'] * 100:.1f} %",
    "real_2025": f"{ref['REAL_2025'] * 100:.1f} %",
    # E5 leakage
    "auc_leak": f"{leak.auc.iloc[0]:.2f}", "auc_clean": f"{leak.auc.iloc[1]:.2f}",
    # E6 indexation
    "idx_engagements": f"{int(gap.engagements):,}", "idx_gap": eur_k(gap.missed_indexation_eur),
    # E7 DSO
    "dso_wine_oct26": f"{ref['DSO_WINE_OCT26']:.0f} days", "dso_firm_oct26": f"{ref['DSO_OCT26']:.0f} days",
    "dso_wine_delta": f"{ref['DSO_WINE_OCT26'] - wine_py:+.0f} days", "wine_cash": eur_k(wine_cash),
    # E8 adoption
    "adopt_pre": f"{ref['ADOPT_SP_ZC_PRE'] * 100:.0f} %", "adopt_post": f"{ref['ADOPT_SP_ZC_POST'] * 100:.0f} %",
    "views_ratio": f"x{coach.loc['Zone C', 'ratio']:.1f}",
    # other KPIs
    "ontime_ytd26": f"{ref['ONTIME_YTD26'] * 100:.1f} %", "active_oct26": f"{ref['ACTIVE_OCT26']:,.0f}",
    "retention_oct26": f"{ref['RETENTION_OCT26'] * 100:.1f} %", "overdue_oct26": f"{ref['OVERDUE_PCT_OCT26'] * 100:.1f} %",
    "late_entry": f"{mc.loc[m('2026-10-01'), 'missing_on_5th'] * 100:.1f} %",
    "training_2025": f"{tr.loc[2025, 'actions']:.0f} actions, {tr.loc[2025, 'hours']:,.0f} h",
    "hours_fte": f"{ref['HOURS_PER_FTE_2025']:.0f} h",
    # public
    "agencies_marne": f"{int(dept.set_index('dept').loc['51', 'cder_agencies'])}",
    "units_marne": f"{int(units['51'])}", "units_r44": f"{int(units['R44']):,}", "units_6dept": f"{int(dept.accounting_units.sum()):,}",
    "crea_6dept_2025": f"{int(dept.creations_2025.sum()):,}", "crea_marne_2025": f"{int(dept.set_index('dept').loc['51', 'creations_2025']):,}",
    "eu_ent": f"{eu.loc[2021, 'enterprises']:,.0f} to {eu.loc[2024, 'enterprises']:,.0f}",
    "eu_emp": f"{eu.loc[2021, 'persons_employed']:,.0f} to {eu.loc[2024, 'persons_employed']:,.0f}",
    "eu_turn": f"€{eu.loc[2021, 'net_turnover_meur'] / 1000:.1f} bn to €{eu.loc[2024, 'net_turnover_meur'] / 1000:.1f} bn",
    "eu_turn_pp": f"€{eu.loc[2024, 'turnover_per_person_teur']:.0f} k",
    "rev_per_staff": eur_k(ref["BILLED_2025"] / k[(k.site == "All sites") & (k.month_start.dt.year == 2025)].fte.mean()),
}
save_key_numbers(K)

NNBSP = " "


def fr(v: str) -> str:
    """English display string -> French typography: 89,6 M€, 1 234, 0,60, 'à', 'jours'."""
    v = re.sub(r"€([\d.,]+) (M|k|bn)", lambda m: f"{m.group(1)} {'Md' if m.group(2) == 'bn' else m.group(2)}€", v)
    v = re.sub(r"(?<=\d),(?=\d{3})", "#", v)
    v = re.sub(r"(?<=\d)\.(?=\d)", ",", v)
    v = v.replace("#", NNBSP).replace(" to ", " à ").replace(" days", " jours").replace(" actions,", " actions,")
    return v


(OUT / "key_numbers_fr.json").write_text(json.dumps({k: fr(v) for k, v in K.items()}, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"key_numbers.json: {len(K)} numbers")

"""Check that the analysis finds the 8 planted events (data/_hidden_truth.csv, local only) from its own outputs only,
and that the December peak is classified 'not escalated'. Writes data/output/truth_check.csv (event, found, evidence).
When the hidden file is absent (public clone), the check still runs on the outputs and says so.
Run: python src/compare_truth.py
"""
from __future__ import annotations

import sys

import pandas as pd

from common import DATA, OUT

sig = pd.read_csv(OUT / "signals.csv")
simp = pd.read_csv(OUT / "simpson.csv").set_index("service")
leak = pd.read_csv(OUT / "churn_leakage.csv")
coach = pd.read_csv(OUT / "adoption_coaching.csv").set_index("zone")
idx = sig[sig.signal == "Fee indexation not applied"].entity.str.split(" / ").str[0].sort_values().tolist()


def s(name):
    return sig[sig.signal == name]


checks = [
    ("E1", list(s("WIP build-up").entity) == ["Site 07"], f"WIP flagged: {list(s('WIP build-up').entity)}, max {s('WIP build-up').value.max():.0f} days"),
    ("E2", s("December billing peak").classification.eq("not escalated").all(), f"Dec 2025 MoM {s('December billing peak').value.iloc[0]:+.1%}, classified {s('December billing peak').classification.iloc[0]}"),
    ("E3", s("Duplicate client IDs").value.iloc[0] == 310, f"{int(s('Duplicate client IDs').value.iloc[0])} clients under two IDs"),
    ("E4", simp.loc["Total", "delta"] > 0 and (simp.drop("Total").delta < 0).all(), f"total {simp.loc['Total','delta']*100:+.2f} pt, lines {', '.join(f'{k} {v*100:+.2f}' for k, v in simp.drop('Total').delta.items())}"),
    ("E5", leak.auc.iloc[0] > 0.95 and leak.auc.iloc[1] < 0.8, f"AUC {leak.auc.iloc[0]:.3f} with the leaking field, {leak.auc.iloc[1]:.3f} without"),
    ("E6", idx == ["Site 03", "Site 06", "Site 11", "Site 14"], f"Farming indexation not applied: {', '.join(idx)}"),
    ("E7", list(s("DSO increase").entity) == ["Winegrowing"], f"DSO increase flagged: {list(s('DSO increase').entity)} ({s('DSO increase').value.iloc[0]:+.1f} days)"),
    ("E8", coach.loc["Zone C", "ratio"] >= 2.5 and coach.drop("Zone C").ratio.max() < 1.5, f"Zone C weekly views x{coach.loc['Zone C','ratio']:.1f} after coaching (others <= x{coach.drop('Zone C').ratio.max():.1f})"),
]
res = pd.DataFrame(checks, columns=["event_id", "found", "evidence"])
truth_file = DATA / "_hidden_truth.csv"
if truth_file.exists():
    res = pd.read_csv(truth_file)[["event_id", "event", "classification"]].merge(res, on="event_id")
else:
    print("(hidden truth file not present: checks run on the outputs only)")
res.to_csv(OUT / "truth_check.csv", index=False)
print(res[["event_id", "found", "evidence"]].to_string(index=False))
print(f"{res.found.sum()} / {len(res)} events found")
sys.exit(0 if res.found.all() else 1)

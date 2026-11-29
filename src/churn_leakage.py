"""E5 / M7: a client churn-risk score, with and without a leaking field. No LLM: a logistic regression on SQL features.
Snapshot 31 Oct 2025 (sql/05_drivers.sql, out_churn_features); target = client left between Nov 2025 and Oct 2026.
`termination_reason` comes from today's client master and is filled only AFTER a client leaves: using it is target leakage.
Writes data/output/churn_leakage.csv. Run: python src/churn_leakage.py
"""
from __future__ import annotations

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from common import OUT

df = pd.read_csv(OUT / "churn_features.csv", keep_default_na=False)
y = df.churned_next_12m
num = ["tenure_years", "n_services", "has_payroll", "tv_12m", "avg_days_to_pay", "share_paid_late", "late_deadlines"]
X_clean = pd.concat([df[num], pd.get_dummies(df.segment, prefix="seg", dtype=float)], axis=1)
X_leak = pd.concat([X_clean, pd.get_dummies(df.termination_reason.replace("", "none"), prefix="reason", dtype=float)], axis=1)

rows = []
for name, X in [("With termination_reason (leaks the outcome)", X_leak), ("Without termination_reason (fixed)", X_clean)]:
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(Xtr, ytr)
    p = m.predict_proba(Xte)[:, 1]
    top = pd.Series(p, index=yte.index).nlargest(int(len(p) * 0.1)).index
    rows.append({"model": name, "auc": roc_auc_score(yte, p), "precision_top_decile": yte.loc[top].mean(),
                 "base_rate": yte.mean(), "n_test": len(yte), "n_features": X.shape[1]})
res = pd.DataFrame(rows)
res.to_csv(OUT / "churn_leakage.csv", index=False)
print(res[["model", "auc", "precision_top_decile", "base_rate"]].round(3).to_string(index=False))

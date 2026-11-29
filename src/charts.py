"""Matplotlib charts for the PDF (inline SVG) and the README (docs/img/*.png). Every number is read from data/output/.
Each chart says whether it shows PUBLIC DATA or SIMULATED data (corner label).
"""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from common import OUT, ROOT  # noqa: E402

IMG = ROOT / "docs" / "img"
BLUE, GREY, RED, INK, MUTED, GRID, ORANGE, LIGHT, GREEN = "#2A78D6", "#A3A19A", "#D03B3B", "#0B0B0B", "#52514E", "#E1E0D9", "#EB6834", "#C9DDF5", "#1BAF7A"
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "svg.fonttype": "none",
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.facecolor": "white", "axes.facecolor": "white", "legend.frameon": False, "legend.fontsize": 8,
})
o = lambda n, **kw: pd.read_csv(OUT / f"{n}.csv", **kw)  # noqa: E731
PUB, SIM = "DONNÉES PUBLIQUES", "SIMULÉ"
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
c = lambda v: str(v).replace(".", ",")  # noqa: E731  (virgule décimale)


def _dates(ax, step: int = 3) -> None:
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=step))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{MOIS[mdates.num2date(v).month - 1]} {mdates.num2date(v):%y}"))
    ax.tick_params(axis="x", labelsize=7.5)


def _out(fig, label: str, png: str | None = None) -> str:
    fig.text(0.995, 0.99, label, ha="right", va="top", fontsize=7, fontweight="bold", color="#1C5CAB" if label == PUB else "#9A3B12")
    if png:
        IMG.mkdir(parents=True, exist_ok=True)
        fig.savefig(IMG / f"{png}.png", dpi=170, bbox_inches="tight", metadata={"Software": None})
    buf = io.StringIO()
    fig.savefig(buf, format="svg", bbox_inches="tight", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    s = buf.getvalue()
    return s[s.find("<svg"):]


def agencies(w=3.7, h=3.0):
    d = o("public_dept", dtype={"dept": str})
    fig, ax = plt.subplots(figsize=(w, h))
    lab = [f"{r.dept} {r.dept_name}" for r in d.itertuples()]
    ax.barh(lab[::-1], d.cder_agencies[::-1], color=[BLUE if x == "51" else LIGHT for x in d.dept[::-1]])
    for i, v in enumerate(d.cder_agencies[::-1]):
        ax.text(v + 0.1, i, str(v), va="center", fontsize=8)
    ax.set_xlabel("Agences (sitemap des agences de cder.fr)")
    ax.grid(axis="y", visible=False)
    return _out(fig, PUB)


def density(w=3.7, h=3.0):
    d = o("public_dept", dtype={"dept": str})
    fig, ax = plt.subplots(figsize=(w, h))
    lab = [f"{r.dept} {r.dept_name}" for r in d.itertuples()]
    ax.barh(lab[::-1], d.units_per_10k_creations[::-1], color=GREY)
    for i, (u, v) in enumerate(zip(d.accounting_units[::-1], d.units_per_10k_creations[::-1])):
        ax.text(v + 3, i, f"{v:.0f}  ({u} unités)", va="center", fontsize=7.5)
    ax.set_xlim(0, d.units_per_10k_creations.max() * 1.6)
    ax.set_xlabel("Unités comptables pour 10 000 créations (2025)")
    ax.grid(axis="y", visible=False)
    return _out(fig, PUB)


def creations(w=3.7, h=3.0):
    c = o("public_creations", dtype={"dept": str})
    c = c[c.year >= 2019]
    fig, ax = plt.subplots(figsize=(w, h))
    for dep, g in c.groupby("dept"):
        base = g[g.year == 2019].creations.iloc[0]
        ax.plot(g.year, g.creations / base * 100, lw=2.2 if dep == "51" else 1.1, color=BLUE if dep == "51" else GREY,
                label=f"{dep} {g.dept_name.iloc[0]}" if dep == "51" else None)
    ax.axhline(100, color=MUTED, lw=0.6)
    ax.set_ylabel("Créations d'entreprises, base 100 en 2019")
    ax.legend(["51 Marne ; gris : 02, 08, 10, 77, 89"], loc="upper left", fontsize=7)
    return _out(fig, PUB)


def eurostat(w=3.7, h=3.0):
    e = o("public_eurostat")
    fig, ax = plt.subplots(figsize=(w, h))
    for col, lab, colr in [("enterprises", "Entreprises", GREY), ("persons_employed", "Personnes occupées", BLUE), ("net_turnover_meur", "Chiffre d'affaires net", ORANGE)]:
        ax.plot(e.year, e[col] / e[col].iloc[0] * 100, marker="o", ms=3, color=colr, label=lab)
    ax.set_xticks(e.year)
    ax.set_ylabel("Indice, base 100 en 2021")
    ax.legend(loc="upper left")
    return _out(fig, PUB)


def december(w=5.4, h=2.7, png=None):
    d = o("december", parse_dates=["month_start"])
    fig, ax = plt.subplots(figsize=(w, h))
    cols = [ORANGE if m.month == 12 else LIGHT for m in d.month_start]
    ax.bar(d.month_start, d.billed / 1e6, width=22, color=cols)
    ax.set_ylabel("Honoraires facturés par mois (M€)")
    ax2 = ax.twinx()
    r = d[d.month_start >= "2024-12-01"]
    ax2.plot(r.month_start, r.billed_r12 / 1e6, color=INK, lw=1.6, label="Cumul 12 mois (à droite)")
    ax2.set_ylim(0, r.billed_r12.max() / 1e6 * 1.15)
    ax2.set_ylabel("Cumul 12 mois (M€)")
    ax2.spines["right"].set_visible(True)
    ax2.grid(False)
    dec = d[d.month_start == "2025-12-01"].iloc[0]
    ax.set_ylim(0, d.billed.max() / 1e6 * 1.55)
    ax.annotate(f"Déc. 2025 : {dec.billed_mom * 100:+.0f} % vs nov., " + c(f"{dec.billed_yoy * 100:+.1f}") + f" % sur un an\nfactures de fin d'exercice : saisonnier, non remonté",
                (dec.month_start, dec.billed / 1e6), xytext=(0.02, 0.97), textcoords="axes fraction", va="top", fontsize=7.5,
                arrowprops={"arrowstyle": "-", "color": MUTED})
    ax2.legend(loc="upper right", fontsize=7)
    _dates(ax, 4)
    return _out(fig, SIM, png)


def wip(w=5.4, h=2.7, png=None):
    k = o("wip_site", parse_dates=["month_start"])
    k = k[k.month_start >= "2025-01-01"]
    fig, ax = plt.subplots(figsize=(w, h))
    others = k[~k.site.isin(["All sites", "Site 07"])].groupby("month_start").wip_days.agg(["min", "max"])
    ax.fill_between(others.index, others["min"], others["max"], color=GREY, alpha=0.25, lw=0, label="18 autres sites (min-max)")
    f = k[k.site == "All sites"]
    s = k[k.site == "Site 07"]
    ax.plot(f.month_start, f.wip_days, color=GREY, lw=1.4, label="Cabinet")
    ax.plot(s.month_start, s.wip_days, color=RED, lw=2, label="Site 07")
    ax.axvline(pd.Timestamp("2026-02-27"), color=MUTED, lw=0.8, ls="--")
    ax.text(pd.Timestamp("2026-02-20"), ax.get_ylim()[1] * 0.93, "3 départs\nnon remplacés", ha="right", fontsize=7.5, color=MUTED)
    ax.set_ylabel("Encours non facturé, en jours de production")
    ax.legend(loc="upper left", ncol=3, fontsize=7.5)
    ax.set_ylim(0, s.wip_days.max() * 1.25)
    _dates(ax, 3)
    return _out(fig, SIM, png)


def simpson(w=5.4, h=2.7):
    s = o("simpson")
    order = ["BK", "AA", "PAY", "LEG", "ADV", "Total"]
    names = {"BK": "Tenue\ncomptable", "AA": "Comptes\nannuels", "PAY": "Paie", "LEG": "Juridique", "ADV": "Conseil", "Total": "TOTAL"}
    s = s.set_index("service").loc[order]
    fig, ax = plt.subplots(figsize=(w, h))
    x = range(len(s))
    ax.bar([i - 0.2 for i in x], s.real_2025 * 100, 0.38, color=GREY, label="Janv.-oct. 2025")
    ax.bar([i + 0.2 for i in x], s.real_2026 * 100, 0.38, color=[RED if d < 0 else GREEN for d in s.delta], label="Janv.-oct. 2026")
    for i, d in enumerate(s.delta):
        ax.text(i, max(s.real_2025.iloc[i], s.real_2026.iloc[i]) * 100 + 1, c(f"{d * 100:+.1f}"), ha="center", fontsize=7.5,
                color=RED if d < 0 else GREEN, fontweight="bold")
    ax.set_xticks(list(x), [names[i] for i in order], fontsize=7.5)
    ax.set_ylim(70, 125)
    ax.set_ylabel("Taux de réalisation (%)")
    ax.legend(loc="upper left", ncol=2)
    return _out(fig, SIM)


def indexation(w=4.2, h=2.7):
    r = o("real_farming")
    g = r.groupby(["grp", "yr"]).realisation.mean().unstack()
    fig, ax = plt.subplots(figsize=(w, h))
    x = range(len(g))
    ax.bar([i - 0.2 for i in x], g[2025] * 100, 0.38, color=GREY, label="Janv.-oct. 2025")
    ax.bar([i + 0.2 for i in x], g[2026] * 100, 0.38, color=[GREEN, RED], label="Janv.-oct. 2026")
    for i in x:
        ax.text(i + 0.2, g[2026].iloc[i] * 100 + 0.6, c(f"{(g[2026].iloc[i] - g[2025].iloc[i]) * 100:+.1f} pt"), ha="center", fontsize=7.5)
    ax.set_xticks(list(x), ["Agriculture, 15 sites\n(indexés +3 %)", "Agriculture, 4 sites\n(non indexés)"], fontsize=8)
    ax.set_ylim(75, 95)
    ax.set_ylabel("Réalisation, agriculture (%)")
    ax.legend(loc="upper right", fontsize=7)
    return _out(fig, SIM)


def dso(w=4.2, h=2.7):
    d = o("dso_segment", parse_dates=["month_start"])
    d = d[d.month_start >= "2025-01-01"]
    fig, ax = plt.subplots(figsize=(w, h))
    for seg, g in d.groupby("segment"):
        ax.plot(g.month_start, g.dso, color=ORANGE if seg == "Winegrowing" else GREY, lw=2 if seg == "Winegrowing" else 0.9,
                label="Viticulture" if seg == "Winegrowing" else None)
    ax.plot([], [], color=GREY, lw=0.9, label="4 autres segments")
    ax.set_ylabel("DSO (jours)")
    ax.legend(loc="upper left")
    _dates(ax, 4)
    return _out(fig, SIM)


def adoption(w=5.2, h=2.6):
    a = o("adoption_week", parse_dates=["week_start"])
    a = a[a.report == "Site performance"]
    fig, ax = plt.subplots(figsize=(w, h))
    for z, g in a.groupby("zone"):
        ax.plot(g.week_start, g.adoption.rolling(4, min_periods=1).mean() * 100, color=RED if z == "Zone C" else GREY, lw=2 if z == "Zone C" else 0.9,
                label="Zone C" if z == "Zone C" else None)
    ax.plot([], [], color=GREY, lw=0.9, label="Zones A, B, D")
    ax.axvline(pd.Timestamp("2026-05-11"), color=MUTED, ls="--", lw=0.8)
    ax.text(pd.Timestamp("2026-05-15"), 8, "session d'accompagnement\n(semaine du 11 mai)", fontsize=7.5, color=MUTED)
    ax.set_ylabel("Managers ouvrant « Site performance »\ndans la semaine (%, moyenne 4 semaines)")
    ax.set_ylim(0, 105)
    ax.legend(loc="lower right")
    _dates(ax, 2)
    return _out(fig, SIM)


def leakage(w=3.6, h=2.4):
    lk = o("churn_leakage")
    fig, ax = plt.subplots(figsize=(w, h))
    ax.barh(["Sans le champ\nqui fuit", "Avec\ntermination_reason"], [lk.auc.iloc[1], lk.auc.iloc[0]], color=[BLUE, RED])
    for i, v in enumerate([lk.auc.iloc[1], lk.auc.iloc[0]]):
        ax.text(v - 0.02, i, c(f"{v:.2f}"), va="center", ha="right", color="white", fontweight="bold")
    ax.axvline(0.5, color=MUTED, lw=0.8, ls=":")
    ax.set_xlim(0, 1)
    ax.set_xlabel("AUC sur des clients mis de côté (0,5 = hasard)")
    ax.grid(axis="y", visible=False)
    return _out(fig, SIM)


def duplicates(w=4.0, h=2.4):
    m = o("merge_impact", parse_dates=["month_start"])
    m = m[m.month_start >= "2025-06-01"]
    fig, ax = plt.subplots(figsize=(w, h))
    ax.plot(m.month_start, m.wip_unmapped / 1e3, color=RED, lw=1.6, label="Identifiants bruts (sans correspondance)")
    ax.plot(m.month_start, m.wip_mapped / 1e3, color=BLUE, lw=1.6, label="Après la table de correspondance")
    ax.axvline(pd.Timestamp("2025-09-01"), color=MUTED, ls="--", lw=0.8)
    ax.set_ylabel("Encours non facturé, Site 19 (k€)")
    ax.legend(loc="upper left")
    _dates(ax, 4)
    return _out(fig, SIM)


def month_close(w=4.0, h=2.4):
    m = o("month_close", parse_dates=["month_start"]).tail(6)
    fig, ax = plt.subplots(figsize=(w, h))
    lab = [d.strftime("%b %y") for d in m.month_start]
    ax.bar(lab, m.missing_on_5th * 100, color=ORANGE)
    for i, v in enumerate(m.missing_on_5th):
        ax.text(i, v * 100 + 0.3, c(f"{v * 100:.1f} %"), ha="center", fontsize=7.5)
    ax.set_ylabel("Heures encore manquantes" + chr(10) + "le 5 du mois suivant (%)")
    ax.text(0.02, 0.95, "Le 10 : 0 % manquant", transform=ax.transAxes, fontsize=7.5, color=BLUE, va="top")
    ax.set_ylim(0, 14)
    return _out(fig, SIM)


def build_all() -> dict[str, str]:
    return {"agencies": agencies(), "density": density(), "creations": creations(), "eurostat": eurostat(),
            "december": december(png="december_peak"), "wip": wip(png="wip_site07"), "simpson": simpson(), "indexation": indexation(),
            "dso": dso(), "adoption": adoption(), "leakage": leakage(), "duplicates": duplicates(), "month_close": month_close()}


if __name__ == "__main__":
    c = build_all()
    print(f"{len(c)} charts, PNG in docs/img/")

"""Collect the public data (polite: neutral User-Agent, >= 1 request per second per host, disk cache in data/raw/http/).
Writes clean tables to data/public/ and the HTTP log to data/public/collection_log.csv.
Sources: job offer on CDER's careers portal, cder.fr home page + agency sitemap, SIRENE (Recherche
d'entreprises API: counts only, no rows stored), Eurostat SBS (M69.2), INSEE Melodi (business creations),
date.nager.at (public holidays), BODACC (one attempt allowed after its rate-limit reset, else documented abandon).
If a file already exists in data/public/ and the network fails, the existing file is kept (re-run without network).
Run: python src/collect_public.py
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys

import pandas as pd

from common import LOG, PUBLIC, REF, polite_get

DEPTS = ["02", "08", "10", "51", "77", "89"]
DEPT_NAMES = {"02": "Aisne", "08": "Ardennes", "10": "Aube", "51": "Marne", "77": "Seine-et-Marne", "89": "Yonne"}
API = "https://recherche-entreprises.api.gouv.fr/search"


def save(df: pd.DataFrame, name: str) -> None:
    PUBLIC.mkdir(parents=True, exist_ok=True)
    df.to_csv(PUBLIC / f"{name}.csv", index=False)
    print(f"  {name}.csv {df.shape}")


def step(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        exists = (PUBLIC / f"{name}.csv").exists()
        print(f"  {name}: {str(exc)[:140]} -> {'kept existing file' if exists else 'MISSING'}")


# 1. job offer facts (JSON embedded in the careers page; the page lists several CDER offers)
def offer():
    html = polite_get("https://careers.flatchr.io/company/cder/vacancy/5qorw9wyerodyelr-data-analyst-h-f").decode("utf-8", "replace")
    i = html.find('"reference":"DA-Si')
    j = html.rfind('{"id"', 0, i)
    obj, _ = json.JSONDecoder().raw_decode(html[j:])
    keep = ["reference", "created_at", "updated_at", "start_date", "contract_type", "worker_status", "education_level",
            "remote", "salary", "salary_max", "currency", "period", "experience"]
    rows = [{"field": k, "value": obj.get(k)} for k in keep if k in obj]
    rows.append({"field": "title", "value": obj.get("title")})
    save(pd.DataFrame(rows), "offer_facts")


# 2-3. cder.fr: home page (sectors served) + agency sitemap (19 agencies). 2 requests in total.
def cder_site():
    home = polite_get("https://www.cder.fr/").decode("utf-8", "replace").lower()
    probe = {"Farmers and livestock breeders": r"agricult|éleveur", "Winegrowers": r"viticult|vigneron",
             "Craftspeople": r"artisan", "Retailers": r"commerçant", "Liberal professions": r"professions? lib",
             "Business creators": r"créat"}
    save(pd.DataFrame([{"sector": s, "found_on_home_page": bool(re.search(p, home))} for s, p in probe.items()]), "cder_sectors")
    sm = polite_get("https://www.cder.fr/agence-sitemap.xml").decode("utf-8", "replace")
    n = len(re.findall(r"<loc>[^<]*/agence[^<]*</loc>", sm)) or len(re.findall(r"<loc>", sm))
    ref = pd.read_csv(REF / "sites_public.csv")
    save(pd.DataFrame([{"agencies_in_sitemap": n, "agencies_in_reference_table": len(ref)}]), "cder_agencies_check")


# 4. SIRENE: CDER legal unit facts (no officers) + counts of active accounting legal units per department
def sirene():
    d = json.loads(polite_get(f"{API}?q=303242572"))
    r = next(x for x in d["results"] if x["siren"] == "303242572")
    c = r.get("complements", {})
    facts = {"siren": r["siren"], "name": r.get("nom_complet"), "legal_form_code": r.get("nature_juridique"),
             "naf": r.get("activite_principale"), "headcount_band_code": r.get("tranche_effectif_salarie"),
             "open_establishments": r.get("nombre_etablissements_ouverts"), "category": r.get("categorie_entreprise"),
             "ess": c.get("est_ess"), "head_office_postcode": r.get("siege", {}).get("code_postal")}
    save(pd.DataFrame([facts]), "cder_sirene")
    rows = []
    for dep in DEPTS:
        d = json.loads(polite_get(f"{API}?activite_principale=69.20Z&departement={dep}&etat_administratif=A&per_page=1"))
        rows.append({"dept": dep, "dept_name": DEPT_NAMES[dep], "accounting_units_69_20Z": d["total_results"]})
    d = json.loads(polite_get(f"{API}?activite_principale=69.20Z&region=44&etat_administratif=A&per_page=1"))
    rows.append({"dept": "R44", "dept_name": "Grand Est region", "accounting_units_69_20Z": d["total_results"]})
    save(pd.DataFrame(rows), "sirene_accounting_units")


# 5. Eurostat SBS, France, NACE M69.2 (accounting, bookkeeping, auditing, tax consultancy)
def eurostat():
    d = json.loads(polite_get("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sbs_ovw_act?geo=FR&nace_r2=M692&lang=en"))
    ind = d["dimension"]["indic_sbs"]["category"]
    yrs = d["dimension"]["time"]["category"]["index"]
    ny = len(yrs)
    rows = []
    for code, pi in ind["index"].items():
        for y, yi in yrs.items():
            v = d["value"].get(str(pi * ny + yi))
            if v is not None:
                rows.append({"indicator": code, "label": ind["label"][code], "year": int(y), "value": v})
    df = pd.DataFrame(rows)
    keep = df[df.indicator.isin(["ENT_NR", "EMP_NR", "SAL_NR", "NETTUR_MEUR", "NETTUR_EMP_TEUR", "EMP_ENT_NR"])]
    save(keep if len(keep) else df, "eurostat_m692_fr")


# 6. INSEE Melodi: business creations by department (total and micro-entrepreneurs)
def insee():
    rows = []
    for dep in DEPTS:
        d = json.loads(polite_get(f"https://api.insee.fr/melodi/data/DS_SIDE_CREA_ENT_DEP_REG_NAT_CJ?GEO=DEP-{dep}&maxResult=200"))
        for o in d["observations"]:
            lf = o["dimensions"].get("LEGAL_FORM")
            if lf in ("_T", "MICRO"):
                rows.append({"dept": dep, "dept_name": DEPT_NAMES[dep], "year": int(o["dimensions"]["TIME_PERIOD"]),
                             "series": "total" if lf == "_T" else "micro_entrepreneurs",
                             "creations": o["measures"]["OBS_VALUE_NIVEAU"]["value"]})
    df = pd.DataFrame(rows).groupby(["dept", "dept_name", "year", "series"], as_index=False)["creations"].sum()
    save(df.sort_values(["dept", "year", "series"]), "insee_creations")


# 7. Public holidays (France), fallback: legal list
def holidays():
    rows = []
    for y in (2024, 2025, 2026):
        for h in json.loads(polite_get(f"https://date.nager.at/api/v3/PublicHolidays/{y}/FR")):
            if h.get("global", True):
                rows.append({"date": h["date"], "name": h["name"]})
    save(pd.DataFrame(rows), "holidays_fr")


# 8. BODACC: rate-limited (429) until 2026-12-01; one attempt allowed only after that date, else documented abandon
def bodacc():
    if dt.date.today() < dt.date(2026, 12, 1):
        LOG.append({"url": "bodacc-datadila.opendatasoft.com (annonces-commerciales)", "status": "skipped: 429 until 2026-12-01, not retried"})
        print("  bodacc: skipped (rate limit until 2026-12-01; optional source, documented)")
        return
    url = ("https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/records"
           "?select=numerodepartement,count(*)%20as%20n&group_by=numerodepartement&where=familleavis%3D%22collective%22"
           "%20and%20numerodepartement%20in%20(%2202%22,%2208%22,%2210%22,%2251%22,%2277%22,%2289%22)")
    d = json.loads(polite_get(url))
    save(pd.DataFrame(d["results"]), "bodacc_collective")


if __name__ == "__main__":
    for name, fn in [("offer_facts", offer), ("cder_sectors", cder_site), ("cder_sirene", sirene), ("eurostat_m692_fr", eurostat),
                     ("insee_creations", insee), ("holidays_fr", holidays), ("bodacc_collective", bodacc)]:
        print("==", name)
        step(name, fn)
    log = pd.DataFrame(LOG)
    if len(log):
        log["checked"] = dt.date.today().isoformat()
        log.to_csv(PUBLIC / "collection_log.csv", index=False)
    sys.exit(0)

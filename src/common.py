"""Shared constants and helpers for the CDER case study.
Every builder (PDF, dashboard, workbook, README check) reads its key numbers from one file,
data/output/key_numbers.json, so the same figure is shown everywhere.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"          # messy simulated exports + HTTP cache, never pushed (regenerated)
PUBLIC = DATA / "public"    # clean public tables, pushed
REF = DATA / "reference"    # hand-coded public reference tables, pushed
SIM = DATA / "sim"          # clean simulated tables read by Power BI and Excel, pushed
OUT = DATA / "output"       # SQL results, pushed
SITE = ROOT / "site"

TITLE = "CDER: a first-year data plan for a 19-site accounting and advisory firm, from scattered exports to KPIs managers actually use"
SHORT = "CDER: a first-year data plan, from scattered exports to KPIs managers use"
REPO = "cder-kpi-steering-case-study"
PDF_NAME = "cder_kpi_steering_case_study.pdf"
PAGES_URL = f"https://albt-france.github.io/{REPO}"
USER_AGENT = "cder-case-study/1.0"
FOOT = "Independent case study based on public data · not affiliated with or endorsed by CDER"
FICT = "a fictional multi-site accounting and advisory firm of similar scale"
# keep on ONE line, word for word (rule: the only mention of the assistant)
AI = "AI-assisted workflow: I used Claude, mainly to write scripts faster. I drove the project: I defined the questions, chose and validated the data sources, made the analytical decisions and checked every result."
OFFER_URL = "https://careers.flatchr.io/company/cder/vacancy/5qorw9wyerodyelr-data-analyst-h-f"
ACCESSED = "29 Nov 2026"


def save_key_numbers(numbers: dict[str, str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "key_numbers.json").write_text(json.dumps(numbers, indent=1, ensure_ascii=False), encoding="utf-8")


def key_numbers() -> dict[str, str]:
    return json.loads((OUT / "key_numbers.json").read_text(encoding="utf-8"))


_last: dict[str, float] = {}
LOG: list[dict] = []


def polite_get(url: str, *, delay: float = 1.1, cache: bool = True, timeout: int = 60) -> bytes:
    """GET with a neutral User-Agent, >= 1 s between requests to the same host, a disk cache in data/raw/http/
    and a log of HTTP codes. No retry on 401/403/429/202: blocked means blocked."""
    import requests  # noqa: PLC0415
    from urllib.parse import urlparse  # noqa: PLC0415

    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    path = RAW / "http" / key
    if cache and path.exists():
        LOG.append({"url": url, "status": 200, "from": "disk cache (only 200 responses are cached)"})
        return path.read_bytes()
    host = urlparse(url).netloc
    wait = delay - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    _last[host] = time.time()
    LOG.append({"url": url, "status": r.status_code, "from": "network"})
    if r.status_code != 200:
        raise RuntimeError(f"{r.status_code} for {url} (blocked or missing: fallback, do not insist)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(r.content)
    return r.content

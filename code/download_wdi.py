from __future__ import annotations

import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

from config import PILOT_COUNTRIES, RAW, START_YEAR, END_YEAR, WDI_INDICATORS

WDI_DIR = RAW / "wdi"
META_DIR = RAW / "worldbank_meta"
WDI_DIR.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)

COUNTRY_CODES = ";".join(c["iso3"] for c in PILOT_COUNTRIES)
BASE = "https://api.worldbank.org/v2"
HEADERS = {"User-Agent": "Mozilla/5.0 HistoricalGrowthData/1.0"}


def fetch_json(url: str, retries: int = 3) -> object:
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = Request(url, headers=HEADERS)
            with urlopen(req, timeout=90) as response:
                payload = response.read()
            return json.loads(payload.decode("utf-8"))
        except Exception as exc:  # pragma: no cover - network path
            last_error = exc
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Failed to fetch {url}: {last_error}")


def save_json(path: Path, payload: object) -> dict:
    data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    path.write_bytes(data)
    return {
        "path": str(path),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def download_indicator(indicator: str) -> tuple[str, dict]:
    url = (
        f"{BASE}/country/{quote(COUNTRY_CODES, safe=';')}/indicator/{indicator}"
        f"?date={START_YEAR}:{END_YEAR}&format=json&per_page=20000"
    )
    payload = fetch_json(url)
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise RuntimeError(f"Unexpected World Bank response for {indicator}: {payload}")
    meta = save_json(WDI_DIR / f"{indicator}.json", payload)
    meta.update({"indicator": indicator, "url": url, "rows": len(payload[1])})
    return indicator, meta


def main() -> None:
    retrieved_at = datetime.now(timezone.utc).isoformat()
    manifest = {"retrieved_at": retrieved_at, "indicators": {}}

    country_url = f"{BASE}/country/{quote(COUNTRY_CODES, safe=';')}?format=json&per_page=100"
    country_payload = fetch_json(country_url)
    manifest["country_metadata"] = save_json(META_DIR / "countries.json", country_payload)
    manifest["country_metadata"]["url"] = country_url

    indicator_meta_url = f"{BASE}/indicator/{quote(';'.join(WDI_INDICATORS), safe=';')}?format=json&per_page=1000"
    try:
        indicator_payload = fetch_json(indicator_meta_url)
        manifest["indicator_metadata"] = save_json(META_DIR / "indicators.json", indicator_payload)
        manifest["indicator_metadata"]["url"] = indicator_meta_url
    except Exception as exc:
        manifest["indicator_metadata"] = {"error": str(exc), "url": indicator_meta_url}

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(download_indicator, code): code for code in WDI_INDICATORS}
        for future in as_completed(futures):
            indicator, meta = future.result()
            manifest["indicators"][indicator] = meta
            print(f"downloaded {indicator}: {meta['rows']} rows")

    manifest_path = WDI_DIR / "download_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"manifest: {manifest_path}")


if __name__ == "__main__":
    main()
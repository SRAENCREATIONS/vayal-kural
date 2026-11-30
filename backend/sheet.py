"""Talks to the Vayal Kural Google Sheet.

Two modes:
- SHEET_URL set   -> calls the Apps Script web app inside the Google Sheet.
- SHEET_URL unset -> uses local CSV files (for testing on a PC), in LOCAL_DATA_DIR.
"""
import csv
import os
import threading
import time
from pathlib import Path

import httpx

CACHE_SECONDS = 120  # sheet edits by the officer show up within 2 minutes


class RemoteSheet:
    def __init__(self, url: str, secret: str):
        self.url = url
        self.secret = secret
        self._cache: dict[str, tuple[float, list[dict]]] = {}

    def _post(self, payload: dict) -> dict:
        payload = {"secret": self.secret, **payload}
        r = httpx.post(self.url, json=payload, follow_redirects=True, timeout=15)
        r.raise_for_status()
        data = r.json()
        if not data.get("ok"):
            raise RuntimeError(f"Sheet error: {data.get('error')}")
        return data

    def read(self, tab: str, fresh: bool = False) -> list[dict]:
        hit = self._cache.get(tab)
        if hit and not fresh and time.time() - hit[0] < CACHE_SECONDS:
            return hit[1]
        rows = self._post({"action": "read", "tab": tab})["rows"]
        self._cache[tab] = (time.time(), rows)
        return rows

    def append(self, tab: str, row: dict) -> None:
        self._post({"action": "append", "tab": tab, "row": row})
        self._cache.pop(tab, None)


class LocalSheet:
    """CSV files, one per tab. Same behaviour as the real Sheet, for tests."""

    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    def _path(self, tab: str) -> Path:
        return self.folder / f"{tab}.csv"

    def read(self, tab: str, fresh: bool = False) -> list[dict]:
        p = self._path(tab)
        if not p.exists():
            return []
        with open(p, newline="", encoding="utf-8-sig") as f:
            return [dict(r) for r in csv.DictReader(f)]

    def append(self, tab: str, row: dict) -> None:
        with self._lock:
            p = self._path(tab)
            if p.exists():
                with open(p, newline="", encoding="utf-8-sig") as f:
                    header = next(csv.reader(f), None) or list(row.keys())
            else:
                header = list(row.keys())
            write_header = not p.exists()
            with open(p, "a", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
                if write_header:
                    w.writeheader()
                w.writerow({k: row.get(k, "") for k in header})


def make_sheet():
    url = os.environ.get("SHEET_URL", "").strip()
    if url:
        return RemoteSheet(url, os.environ.get("VAYAL_SECRET", ""))
    # On Vercel only /tmp is writable (and it is wiped often): set SHEET_URL there.
    default = Path("/tmp/vayal_local_data") if os.environ.get("VERCEL") else Path(__file__).parent / "local_data"
    folder = Path(os.environ.get("LOCAL_DATA_DIR", default))
    seed_missing_tabs(folder)
    return LocalSheet(folder)


SEED_DIR = Path(__file__).parent / "seed_data"


def seed_missing_tabs(folder: Path) -> None:
    """Until the Google Sheet is connected, start from the starter tabs
    (all spray advice unapproved; confirmed deadlines approved)."""
    if not SEED_DIR.is_dir():
        return
    folder.mkdir(parents=True, exist_ok=True)
    for src in SEED_DIR.glob("*.csv"):
        dst = folder / src.name
        if not dst.exists():
            dst.write_bytes(src.read_bytes())

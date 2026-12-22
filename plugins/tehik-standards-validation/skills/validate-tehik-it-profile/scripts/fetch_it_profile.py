#!/usr/bin/env python3
"""
Fetch the TEHIK IT Profile document, with cache + bundled-snapshot fallback.

Resolution order:
  1. If --refresh OR cache is missing/older than --max-age-hours: try live download.
  2. Otherwise use the cached copy at ~/.cache/tehik-it-profile/it-profiil.md.
  3. If both fail, fall back to the snapshot bundled at references/it-profile-source.md.

The cache is used only when its document version is at least that of the bundled
snapshot. A download without a recognisable document version (an empty file or an
error page) is rejected and does not replace the cache. If upstream answers 404 or
410, the document was moved or renamed and "upstream_moved" is set.

Prints a single JSON object to stdout describing what was loaded so the
orchestrator can record provenance in the audit report:

  {
    "path": "/abs/path/to/it-profiil.md",
    "url": "https://raw.githubusercontent.com/...",
    "source": "live" | "cached" | "bundled",
    "fetched_at": "2026-05-08T10:23:14Z",   # download time, null for "bundled"
    "sha256": "abcd...",
    "size_bytes": 12345,
    "upstream_moved": false | true,
    "fallback_reason": null | "..."
  }

Exits non-zero only if even the bundled fallback is unreadable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import http.client
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

UPSTREAM_URL = (
    "https://raw.githubusercontent.com/TEHIK-EE/infotehnoloogiline-profiil/"
    "refs/heads/main/IT-profiil.md"
)
DEFAULT_CACHE_DIR = pathlib.Path(
    os.environ.get("TEHIK_IT_PROFILE_CACHE_DIR")
    or pathlib.Path.home() / ".cache" / "tehik-it-profile"
)
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
BUNDLED_SNAPSHOT = SCRIPT_DIR.parent / "references" / "it-profile-source.md"


# Matches "Versioon / version : 2.4.1" and "IT-profiil (versioon 4.1)"
DOC_VERSION_RE = re.compile(
    r"\bversi(?:oo|o)n\b[\s/*]*(?:version\b)?[\s:*|\"']*v?(\d+(?:\.\d+)*)", re.IGNORECASE
)
HTTP_GONE = (404, 410)


def document_version(data: bytes) -> tuple[int, ...]:
    """Return the version from the head of the document, () when not found."""
    m = DOC_VERSION_RE.search(data[:8000].decode("utf-8", errors="replace"))
    return tuple(int(x) for x in m.group(1).split(".")) if m else ()


def file_version(path: pathlib.Path) -> tuple[int, ...]:
    """Return the document version of a file, () when missing or unreadable."""
    try:
        return document_version(path.read_bytes())
    except OSError:
        return ()


def sha256_of(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def mtime_iso(path: pathlib.Path) -> str:
    mtime = dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc)
    return mtime.strftime("%Y-%m-%dT%H:%M:%SZ")


def cache_age_hours(cache_file: pathlib.Path) -> float | None:
    if not cache_file.exists():
        return None
    mtime = dt.datetime.fromtimestamp(cache_file.stat().st_mtime, dt.timezone.utc)
    return (dt.datetime.now(dt.timezone.utc) - mtime).total_seconds() / 3600


def try_download(url: str, dest: pathlib.Path, timeout_s: int) -> tuple[str | None, bool]:
    """Download url to dest. Return (error, moved), where error is None on success."""
    req = urllib.request.Request(url, headers={"User-Agent": "tehik-standards-validation/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            data = resp.read()
        if not document_version(data):
            return "unexpected content: no document version found", False
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(dest)
        return None, False
    except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
        moved = isinstance(e, urllib.error.HTTPError) and e.code in HTTP_GONE
        return f"{type(e).__name__}: {e}", moved


def emit(payload: dict) -> None:
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cache-dir", type=pathlib.Path, default=DEFAULT_CACHE_DIR)
    p.add_argument("--refresh", action="store_true", help="Force live download, ignore cache age")
    p.add_argument("--offline", action="store_true", help="Never attempt live download")
    p.add_argument("--max-age-hours", type=float, default=24.0, help="Use cache if younger than this; otherwise try live")
    p.add_argument("--timeout", type=int, default=15, help="HTTP timeout seconds")
    p.add_argument("--url", default=UPSTREAM_URL)
    args = p.parse_args()

    cache_file = args.cache_dir / "it-profiil.md"
    age = cache_age_hours(cache_file)
    cached_version = file_version(cache_file)
    cache_usable = bool(cached_version) and cached_version >= file_version(BUNDLED_SNAPSHOT)
    cache_is_fresh = cache_usable and age is not None and age <= args.max_age_hours

    fallback_reason: str | None = None
    source: str | None = None
    chosen: pathlib.Path | None = None
    upstream_moved = False

    should_try_live = not args.offline and (args.refresh or not cache_is_fresh)
    if should_try_live:
        err, upstream_moved = try_download(args.url, cache_file, args.timeout)
        if err is None:
            source, chosen = "live", cache_file
        else:
            fallback_reason = f"live download failed ({err})"
            if upstream_moved:
                fallback_reason += "; the document was moved or renamed upstream, a newer version may exist"

    if chosen is None and cache_usable:
        source, chosen = "cached", cache_file
        if fallback_reason is None and args.offline:
            fallback_reason = "offline mode requested"

    if chosen is None and BUNDLED_SNAPSHOT.exists():
        source, chosen = "bundled", BUNDLED_SNAPSHOT
        if fallback_reason is None:
            fallback_reason = "no usable cache; using bundled snapshot"

    if chosen is None:
        emit({
            "error": "no IT profile source available (live download failed, no cache, no bundled snapshot)",
            "url": args.url,
        })
        return 2

    emit({
        "path": str(chosen.resolve()),
        "url": args.url,
        "source": source,
        "fetched_at": None if source == "bundled" else mtime_iso(chosen),
        "sha256": sha256_of(chosen),
        "size_bytes": chosen.stat().st_size,
        "upstream_moved": upstream_moved,
        "fallback_reason": fallback_reason,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

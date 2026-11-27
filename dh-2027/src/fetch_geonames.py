#!/usr/bin/env python3
"""Download and extract the GeoNames allCountries dump.

Needed for scale classification: without it every place falls back to its NER label,
which yields only three distinct weights and makes the granularity term in T inert.

    python src/fetch_geonames.py

~380 MB zipped, ~1.5 GB extracted. Skips the download if the file is already present.
"""
import sys, zipfile, shutil, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import GEONAMES_DIR, GEONAMES_ALL

URL = "https://download.geonames.org/export/dump/allCountries.zip"
ZIP = GEONAMES_DIR / "allCountries.zip"

def progress(done, total):
    if total <= 0: return
    pct = 100 * done / total
    bar = "#" * int(pct / 2)
    sys.stdout.write(f"\r  [{bar:<50}] {pct:5.1f}%  {done/1e6:6.0f}/{total/1e6:.0f} MB")
    sys.stdout.flush()

def main():
    GEONAMES_DIR.mkdir(parents=True, exist_ok=True)
    if GEONAMES_ALL.exists():
        print(f"already present: {GEONAMES_ALL} ({GEONAMES_ALL.stat().st_size/1e6:.0f} MB)")
        return
    if not ZIP.exists():
        print(f"downloading {URL}")
        try:
            with urllib.request.urlopen(URL, timeout=120) as r, ZIP.open("wb") as out:
                total = int(r.headers.get("Content-Length", 0)); done = 0
                while chunk := r.read(1 << 20):
                    out.write(chunk); done += len(chunk); progress(done, total)
            print()
        except Exception as e:
            ZIP.unlink(missing_ok=True)
            sys.exit(f"\ndownload failed ({type(e).__name__}: {e})\n"
                     f"Fetch it manually into {GEONAMES_DIR}:\n  {URL}")
    if not zipfile.is_zipfile(ZIP):
        ZIP.unlink(missing_ok=True)
        sys.exit("downloaded file is not a zip; re-run to try again")
    print("extracting allCountries.txt ...")
    with zipfile.ZipFile(ZIP) as z, GEONAMES_ALL.open("wb") as out:
        with z.open("allCountries.txt") as src:
            shutil.copyfileobj(src, out, length=1 << 22)
    print(f"ready: {GEONAMES_ALL} ({GEONAMES_ALL.stat().st_size/1e6:.0f} MB)")
    print(f"you can delete {ZIP.name} ({ZIP.stat().st_size/1e6:.0f} MB) if you want the space back")

if __name__ == "__main__":
    main()

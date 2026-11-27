"""Single source of truth for every path in the project.

Resolves against the project root, not the kernel's working directory, so a notebook
behaves the same whether it is launched from the project root or from notebooks/.

    import sys; sys.path.insert(0, "..")      # from notebooks/
    from paths import *
"""
import os
from pathlib import Path

def _find_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "paths.py").exists() and (p / "data").is_dir():
            return p
    return start

# LOCALITY_PROJECT_ROOT redirects the whole tree. Tests set it so a dry run cannot
# write over real data; leave it unset in normal use.
_env = os.environ.get("LOCALITY_PROJECT_ROOT")
ROOT = Path(_env).resolve() if _env else _find_root(Path(__file__).resolve().parent)

RAW        = ROOT / "data" / "raw"
INTERIM    = ROOT / "data" / "interim"
PROCESSED  = ROOT / "data" / "processed"
GAZETTEER  = ROOT / "gazetteer"
REPORTS    = ROOT / "reports"
SRC        = ROOT / "src"

for d in (RAW, INTERIM, PROCESSED, GAZETTEER, REPORTS):
    d.mkdir(parents=True, exist_ok=True)

# ---- raw inputs (never written by the pipeline)
CMU_DIR        = RAW / "MovieSummaries" / "CMU Movie Summary Corpus"
CMU_SUMMARIES  = CMU_DIR / "plot_summaries.txt"
CMU_METADATA   = CMU_DIR / "movie.metadata.tsv"
GEONAMES_DIR   = RAW / "geonames"
GEONAMES_ALL   = GEONAMES_DIR / "allCountries.txt"     # full dump, preferred
GEONAMES_CITIES= GEONAMES_DIR / "cities15000.txt"      # partial fallback
GEONAMES_ADMIN = GEONAMES_DIR / "admin1CodesASCII.txt"   # not read by the pipeline; kept for reference

# ---- interim (regenerable)
CMU_BASE       = INTERIM / "cmu_locations_base.csv"
CMU_LINKED     = INTERIM / "cmu_locations.csv"
NLP_CACHE      = INTERIM / "nlp.jsonl"
WIKIDATA_CACHE = INTERIM / "wikidata_cache.json"
DROPPED_LOG    = INTERIM / "dropped_no_metadata.txt"

# ---- processed (the deliverables)
CMU_US         = PROCESSED / "cmu_us_locations.csv"
FILMITALIA     = PROCESSED / "filmitalia_locations.csv"
WIKIPEDIA_IT   = PROCESSED / "wikipedia_locations.csv"
# notebook 03 writes these next to the originals; they carry the enriched schema
FILMITALIA_ENR = PROCESSED / "filmitalia_locations_enriched.csv"
WIKIPEDIA_ENR  = PROCESSED / "wikipedia_locations_enriched.csv"
LOCALITY_SCORES= PROCESSED / "locality_scores.csv"

# ---- gazetteer
GAZ_REVIEW     = GAZETTEER / "gazetteer_review.csv"
GAZ_BACKUP     = GAZETTEER / "gazetteer_review.csv.bak"
CLASSIFICATIONS= GAZETTEER / "classifications.csv"

# ---- reports
VALIDATION     = REPORTS / "validation_sample.csv"

if __name__ == "__main__":
    print("project root:", ROOT)
    for name, val in sorted(globals().items()):
        if isinstance(val, Path) and name.isupper():
            mark = "ok " if val.exists() else "-- "
            size = f"{val.stat().st_size/1e6:8.1f} MB" if val.is_file() else ""
            print(f"  {mark}{name:16s} {val.relative_to(ROOT)}  {size}")

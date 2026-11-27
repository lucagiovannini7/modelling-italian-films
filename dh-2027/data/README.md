# Data

`raw/` and `interim/` are not tracked — 1.9 GB, all downloadable or regenerable. `processed/`
**is** tracked, so `python src/coefficient.py` works without any of it. `python paths.py` lists
what is present.

## raw/ — original inputs, never written by the pipeline

| | |
|---|---|
| `MovieSummaries/` | CMU Movie Summary Corpus: 42,306 plot summaries scraped from English Wikipedia in 2012, with Freebase metadata. The pipeline reads `plot_summaries.txt` and `movie.metadata.tsv` only. http://www.cs.cmu.edu/~ark/personas/ — Bamman, O'Connor & Smith, ACL 2013 |
| `geonames/allCountries.txt` | 13.5M records, 1.7 GB unpacked, used to type each place by scale. Fetch with `python src/fetch_geonames.py`. CC-BY 4.0, https://download.geonames.org/export/dump/ |
| `geonames/cities15000.txt` | partial fallback, used only if the full dump is absent; scale typing is much coarser |

The Italian corpora are not here: they come from `../../aiucd-2026/`, and their portable
extracts live in `processed/`.

## interim/ — regenerable; delete freely

`cmu_locations_base.csv` and `cmu_locations.csv` (notebook 01, summaries joined to metadata
then to Wikidata), `wikidata_cache.json`, `dropped_no_metadata.txt`, and `nlp.jsonl` — the
cached spaCy pass, 66 MB, which is what lets the later sections rerun in seconds. Rebuilding
`nlp.jsonl` takes about an hour; the rest are quick.

## processed/ — the deliverables (tracked)

| file | rows |
|---|---|
| `filmitalia_locations.csv` · `_enriched.csv` | 3,751 |
| `wikipedia_locations.csv` · `_enriched.csv` | 2,069 |
| `cmu_us_locations.csv` | 20,789 |
| `locality_scores.csv` | 26,609 (T, L, P, LocIndex, `has_geo`) |

`.jsonl` siblings are untracked convenience copies of the same content.

### Shared schema

All three corpora carry the same columns, so they are measured identically:

```
work_id · wikidata_id · title · year · director · country · [country_all] · text
locations · n_locations · mentions · location_types
n_tokens · n_sents · n_settlement · n_nature · n_sents_geo
```

`locations`, `mentions` and `location_types` are JSON arrays of equal length, positionally
aligned; `coefficient.py` refuses any row where the three disagree. `location_types` stores the
scale **type**, not a weight — the mapping lives in `coefficient.py` so the sensitivity analysis
can vary it.

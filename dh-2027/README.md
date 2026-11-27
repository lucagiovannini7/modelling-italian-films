# LocIndex — a locality index for film paratexts

How insistently does a film's synopsis say where it is? `LocIndex` puts that on a 0–1 scale,
so films, kinds of text and national cinemas can be compared. Supporting code and data for a
DH2027 submission; the published predecessor is frozen in [`../aiucd-2026/`](../aiucd-2026/).

## Reproduce the published figures

No spaCy, no GeoNames download — the scored corpora are committed.

```bash
pip install -r requirements.txt
python src/coefficient.py          # under a minute
```

This prints Table 1 of the abstract and writes `data/processed/locality_scores.csv`:

| corpus | ≥1 geographical reference | T | L | P | LocIndex |
|---|---|---|---|---|---|
| Filmitalia (paratexts) | 64.4% | 0.272 | 0.302 | 0.292 | 0.285 |
| Italian Wikipedia (summaries) | 58.5% | 0.220 | 0.271 | 0.273 | 0.246 |
| CMU (US productions) | 72.4% | 0.235 | 0.292 | 0.253 | 0.256 |

Means over films with at least one geographical reference. Every scored row also carries a
`has_geo` flag, so means over *all* films (0.184 / 0.144 / 0.185) are recoverable; the abstract
reports the conditional figures only. If your numbers differ, something upstream has changed —
that is why they are listed.

## The index

```
LocIndexᵢ = 0.5·Tᵢ + 0.3·Lᵢ + 0.2·Pᵢ
```

| | | |
|---|---|---|
| **T** | toponymic explicitness | density and geographical specificity of named places |
| **L** | locative vocabulary | generic references to settlements and natural environments |
| **P** | persistence of localisation | share of sentences carrying any geographical reference |

T weights each toponym inversely to spatial extent — 1.0 street or building, 0.8 town, city or
natural feature, 0.6 region, 0.4 country, 0.2 continent — with an increment when a place is
named in the title. Densities pass through `x/(x+k)`, `k = 0.01`, which is what makes a
per-word density and a per-sentence share commensurable in one weighted sum.

Two properties worth preserving in any change: **every constant is fixed a priori** and nothing
is normalised against the corpus, so scores from different corpora compare directly; and
**synopses with no geographical reference score 0** rather than being excluded, since the
corpora fall silent at different rates.

**`src/coefficient.py` is the only implementation.** Notebook 04 imports it, so notebook and
command-line results cannot drift apart.

## Running the full chain

| # | run | needs | produces |
|---|---|---|---|
| 0 | `python src/fetch_geonames.py` | network, 1.7 GB unpacked | `data/raw/geonames/allCountries.txt` |
| 1 | `notebooks/01_build_cmu.ipynb` | CMU corpus, Wikidata | `data/interim/cmu_locations*.csv` |
| 2 | `notebooks/02_clean_cmu.ipynb` §1–5 | step 1, `en_core_web_sm` | `nlp.jsonl`, `gazetteer_review.csv` |
| 3 | `python src/classify_gazetteer.py` | step 2 | verdicts filled in |
| 4 | `notebooks/02_clean_cmu.ipynb` §6–8 | steps 0 + 3 | `data/processed/cmu_us_locations.csv` |
| 5 | `notebooks/03_enrich_italian.ipynb` | `it_core_news_sm` | `*_enriched.csv` |
| 6 | `notebooks/04_coefficient.ipynb` | steps 4 + 5 | `locality_scores.csv` |

Notebook 02 is entered twice because the gazetteer is classified by script in between. Step 4
does not re-tokenise; step 2's spaCy output is cached in `nlp.jsonl`. Language models install
separately: `python -m spacy download en_core_web_sm` (and `it_core_news_sm`).

**What happens to place names.** NER proposes candidates — 14,678 for CMU — and is not reliable
alone, so each gets a verdict, most frequent first: place 52% of mentions, person 40%, other 6%,
fictional 1%. Accepted names are typed by scale against GeoNames **by feature class, not by
population**: GeoNames gives a place's population to every feature containing it, so the most
populous match is usually wrong (the island beats the country, the *département* beats the
city). Unconfirmable names — largely invented places — are dropped, about 12% of mentions.
Mentions are then recounted against the text, longest match first, because NER undercounts
repetition by ~11%.

## Layout

```
paths.py          every path; import it, never hard-code. LOCALITY_PROJECT_ROOT redirects the tree.
data/             see data/README.md. raw/ and interim/ are not tracked; processed/ is.
gazetteer/        gazetteer_review.csv (verdicts) · classifications.csv (Italian scale types)
notebooks/        01 … 04, in order
src/              coefficient.py (THE implementation) · classify_gazetteer.py + 4 passes · fetch_geonames.py
docs/             METHOD.md · DATA_ISSUES.md · abstract_dh2027.md
reports/          validation_sample.csv · history/ (superseded working documents)
tests/            audit_notebooks.py · two dry-run harnesses
```

## Checks

```bash
python tests/audit_notebooks.py    # syntax and undefined names, all four notebooks
python paths.py                    # every path, its size, whether it exists
python tests/_dryrun.py notebooks/02_clean_cmu.ipynb /tmp/dryrun   # whole notebook, stub spaCy
```

Set `LOCALITY_PROJECT_ROOT` before a dry run so it cannot overwrite real data.

## Limitations

Full account in [`docs/METHOD.md`](docs/METHOD.md); open data defects in
[`docs/DATA_ISSUES.md`](docs/DATA_ISSUES.md). In short: the index reads paratexts, not films;
gazetteer review was by hand for Italian and by rule for English (~85% accurate by type), so
part of any national contrast is a contrast between review regimes; silence correlates with
brevity, so some zeros record lack of opportunity; P re-counts references T and L already
measure, so its influence exceeds its declared weight; and the weights are conventions —
rankings survive reweighting (Spearman ≥ 0.98) but the absolute level does not.

## Citation

> Savi, Alberto, and Luca Giovannini (2026). "Una proposta di approccio computazionale alle
> geografie del cinema italiano." In *AIUCD 2026 Book of Abstracts*. Università di Cagliari.
> https://amsacta.unibo.it/id/eprint/8980/1/AIUCD_2026_ATTI_DEFINITIVO.pdf

Licence CC-BY-SA. CMU and GeoNames keep their own; see `data/README.md`.

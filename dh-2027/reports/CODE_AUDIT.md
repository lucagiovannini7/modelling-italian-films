# Code audit — November 2026

Covers `paths.py`, `src/`, `notebooks/01–04`, `tests/`. Each finding says how it was
established: **measured** (a script over the real data, reproducible), or **read** (found by
reading the code, consequence not yet quantified). Nothing below is an impression.

---

## A. Done in this pass — zero-geography films are no longer dropped

`src/coefficient.py` and `notebooks/04_coefficient.ipynb`.

A film with no toponym and no lexicon hit used to be returned as `None` and dropped. The
formula actually gives it `C = 0`: `dT = dL = 0`, no sentence carries a reference. It is now
scored, flagged `has_geo = False`, and written to `locality_scores.csv` with that column.
`coefficient.describe()` returns both readings and `summarise()` prints both; notebook 04
reports both in the comparison table and the k-sweep.

**Measured.** Re-running `python src/coefficient.py` gives:

| corpus | N | has geography | mean C, all films | mean C, geographic only |
|---|---|---|---|---|
| Filmitalia | 3,751 | 64.4% | **0.184** | 0.285 |
| CMU (US) | 20,789 | 72.4% | **0.189** | 0.261 |
| Italian Wikipedia | 2,069 | 58.5% | **0.144** | 0.246 |

The exclusion rates differ by 14 points across corpora, so conditioning was not neutral. On
all films the Italy/US gap reverses and becomes negligible (0.184 vs 0.189); the
paratext/plot gap is unchanged in size (0.184 vs 0.144). `locality_scores.csv` now holds
26,609 rows, up from 18,674. No row failed to score in any corpus — there are no films with
empty text, so every added row is a true zero, not missing data.

---

## B. Confirmed bugs that still need a decision

### B1. CMU scale types are wrong for 23% of mentions — **measured**

The single largest problem found. It affects `T`, the component carrying weight 0.5, and it
biases the one comparison the paper makes between countries.

`geonames_type()` in notebook 02 is given the GeoNames record with the **highest
population** among those matching a name. GeoNames attaches the population of a place to
every feature that contains it, so the population-max rule systematically selects the wrong
feature class:

| name | record chosen | why | type given | correct |
|---|---|---|---|---|
| Africa | `L CONT` pop 1,548,214,385 | continents carry a continent-sized population | natural **0.8** | continent 0.2 |
| Cuba | `T ISL` pop 11,167,325 | the island carries the country's population | natural **0.8** | nation 0.4 |
| Paris | `A ADM3` pop 4,380,654 | the département outranks the city | region **0.6** | settlement 0.8 |
| Berlin | `A ADM4` pop 3,685,265 | the state outranks the city | region **0.6** | settlement 0.8 |
| Manhattan | `T ISL` pop 1,619,090 | the island outranks the borough | natural 0.8 | neighborhood 1.0 |

There is a second mechanism behind the same symptom: GeoNames stores countries under their
official long name (`Republic of Cuba`), so a plain country name is reachable only through
`alternatenames` — and that branch of the lookup is first-wins with no population
comparison, and reads only the first 8 alternates.

Consequence for the data actually in use:

| name | type used | weight applied | mentions |
|---|---|---|---|
| France | building | **1.0** | 442 |
| Germany | building | **1.0** | 264 |
| Iraq | building | **1.0** | 131 |
| England | region | 0.6 | 551 |
| Vietnam | settlement | 0.8 | 307 |
| China | settlement | 0.8 | 271 |
| Europe | natural | 0.8 | 347 |
| Africa | natural | 0.8 | 245 |

19 of 21 major country names carry the wrong weight (3,609 mentions); only Japan, Mexico and
Canada are right. France and Germany are weighted 1.0 — the tier reserved for streets and
individual buildings. All seven continent names are weighted 0.8 instead of 0.2.

**The bias is asymmetric.** The Italian corpora are typed from the hand-reviewed
`classifications.csv` and get these right: *Francia*, *Germania*, *Russia*, *Cina* → nation
0.4; *Europa*, *Africa*, *America* → continent 0.2. So CMU's `T` is inflated relative to the
Italian corpora, in the comparison the paper rests on.

Re-typing with a feature-class priority instead of raw population changes **490 of 2,817
places and 9,740 of 42,262 mentions (23.0%)**. Direction is mixed: countries and continents
are currently over-weighted, cities currently under-weighted, so the net effect on the CMU
mean cannot be guessed and must be recomputed.

**Not fixed, deliberately.** A first attempt at a replacement rule produced its own errors
(Vietnam → neighborhood, India → natural, Georgia → nation) because of the alternate-names
truncation and because ranking "nation" above "region" breaks US state names. This needs a
disambiguation policy decided on purpose, not a patch. Recommended shape, for discussion:
resolve `fcode == CONT` first; then prefer a country record when the name is a country's
common name; then prefer a populated place over its administrative wrapper when the
populated place is itself significant; use population only to choose among records of the
same class; read all alternate names, not the first 8.

### B2. Person names in the CMU gazetteer carry real weight — **measured**

Survivors of the automated sort, by mentions: `Chad` 182, `South` 103, `Orville` 103,
`Tristan` 86, `White Fang` 30, `Grizzly` 26. These are the ~15% error rate landing on
frequent items rather than the rare tail, which is where it was assumed to be. `Chad` is
typed as a country and weighted 0.4 on 182 mentions that are almost all a first name.

---

## C. Latent and minor — **read**, not yet triggered

1. **Silent default bypasses the exclusion.** Notebook 02 writes
   `scale_type.get(p, "settlement")`, and filters with `scale_type.get(p) != "unverified"`.
   A place missing from `scale_type` entirely passes the filter and is scored 0.8. Complete
   today because `scale_type` is built over all gazetteer values, but the two defaults
   disagree with the stated policy.
2. **Non-deterministic column order.** `places = [p for p in kept if ...]` iterates a `set`,
   so `locations`/`mentions`/`location_types` are written in an order that varies per
   process. Scores are unaffected (sums and maxima), but the file is not byte-reproducible
   between runs. This is the same class of defect as the `setdefault` bug. Fix: `sorted(kept)`.
3. **`unverified` is now dead in `W_SCALE`** (0 occurrences in all three corpora). Leaving it
   means that if `EXCLUDE_UNVERIFIED` is ever set to `False`, unverified places silently take
   0.8 instead of surfacing in the unrecognised-type report. Removing the entry makes that
   visible.
4. **Two Italian places have an empty scale type** and fall back to 0.8: `Sud del Paese`
   (a generic area, should be 0.6) and `Marte` — Mars, in *In vacanza su Marte*, which is not
   a terrestrial location at all.
5. **Guards that hide bad data rather than report it.** `N = max(n_tokens, 1)` turns a zero
   token count into a near-zero denominator; `min(n_sents_geo / s, 1.0)` conceals
   `n_sents_geo > n_sents`, which would mean the two notebooks disagree about sentence
   segmentation. Both should raise.
6. **Partial validation.** Notebook 02 checks array-length consistency on the first 400 rows
   only. `coefficient.score_row` checks all rows, so nothing escapes, but the notebook's own
   check reads as complete and is not.
7. **`ranks()` in notebook 04 cell 12 ignores ties**, assigning distinct ranks by sort
   position. With many tied scores the reported Spearman is slightly off. Use average ranks.
8. **Title bonus limitations.** `title_weight` only considers places that also occur in the
   body text, so a film called *Napoli* whose synopsis never says Napoli earns no title
   bonus — arguably against the stated theory that a title speaks for the whole film. And the
   trailing `\b` in the match means a place ending in punctuation (`Washington, D.C.`) can
   never match a title. Neither is quantified.
9. **Length confound on the unconditional mean** — *measured*. Films with no geography are
   much shorter: median 102 tokens against 350 in CMU, 88 against 200 in Italian Wikipedia,
   113 against 171 in Filmitalia; a fifth to a quarter are under 50 tokens. Part of the zero
   rate is lack of opportunity rather than a choice not to localise. A minimum-length
   sensitivity check belongs beside the dual means.
10. **Stale duplicates in the tree**: `.ipynb_checkpoints/cmu_cleaning_pipeline-checkpoint.ipynb`
    and `data/raw/MovieSummaries/CMU Movie Summary Corpus/cmu_cleaning_pipeline_v2.ipynb`,
    both superseded by `notebooks/02_clean_cmu.ipynb` and both inside the raw-data tree.
11. **`tests/_dryrun.py` and `_dryrun_it.py` take two undocumented positional arguments** and
    traceback without them. No runner script and no README.

---

## D. Checked and found correct

- `n_tokens` is computed identically in notebooks 02 and 03
  (`not t.is_space and not t.is_punct`), so densities are comparable across corpora.
- `n_sents_geo` counts sentences carrying a toponym **or** a lexicon hit in both notebooks.
- `sat()` reads `K` at call time, so the k-sweep is real; verified by the sweep producing
  different means per k (0.233 / 0.184 / 0.137 / 0.090 on Filmitalia).
- The formula exists in exactly one place. Notebook 04 imports it and defines no arithmetic
  of its own.
- `paths.py` resolves from the project root with an environment override; no hardcoded paths
  anywhere in `src/` or the notebooks.
- Every code cell of notebook 04 executes end to end after the change.
- `python tests/audit_notebooks.py` reports all four notebooks clean (syntax, undefined names).

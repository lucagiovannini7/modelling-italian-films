# Changes applied — November 2026

Companion to `reports/CODE_AUDIT.md`, which explains why each change was needed. Every file
touched is listed with the exact location. Backups: `src/coefficient.py.bak`,
`notebooks/02_clean_cmu.ipynb.bak` — delete once you are satisfied.

**The CMU data file has not been regenerated.** `notebooks/02_clean_cmu.ipynb` needs spaCy,
which is not installed where these fixes were applied. Re-run notebooks 02 and 04 to rebuild
`cmu_us_locations.csv` and `locality_scores.csv`. Section 5 gives the projected effect.

---

## 1. `src/coefficient.py`

| where | change |
|---|---|
| module docstring | the line saying films with no spatial reference are excluded now describes C = 0 and `has_geo` |
| `W_SCALE` | removed the `"unverified": 0.8` entry; comment explains that the tier should never appear and must stay visible if it does |
| `score_row()` docstring | rewritten to state why zero-geography films are scored rather than dropped |
| `score_row()`, the early return | `if not places and (n_set + n_nat) == 0: return None` replaced by `has_geo = bool(places) or (n_set + n_nat) > 0` |
| `score_row()`, returned dict | new key `"has_geo"` |
| `score_row()`, denominators | `N = max(..., 1)` / `s = max(..., 1)` replaced by a `ValueError` naming the work_id when either is ≤ 0 |
| `score_row()`, P | `min(n_sents_geo / s, 1.0)` replaced by a `ValueError` when `n_sents_geo > n_sents`, then plain `g / s` |
| `score_rows()` | filter `if x` → `if x is not None` |
| **new** `describe()` | returns `n_all`, `n_geo`, `share_geo`, and mean/median/sd plus T, L, P for both readings |
| `summarise()` | rewritten to print both readings and the share with any geography |
| `OUT_COLS` | `has_geo` added, so the column reaches `locality_scores.csv` |

## 2. `notebooks/02_clean_cmu.ipynb` — code cell 13 (section 6, scale classification)

The cell was replaced. `geonames_type()` is gone; `new_agg()`, `absorb()` and `resolve()`
take its place.

- Resolution is now **by feature class**, with population used only to choose among records
  of the same class. Order: continent record when it dominates the name → the larger of the
  best administrative and the best populated-place record, with an administrative unit named
  after the city inside it (ADM2–ADM5, or holding ≥ 50% of its population) resolved as that
  city → buildings and roads → relief, water and areas.
- **All** alternate names are read, not the first 8, and the alternate-names branch now feeds
  the same per-class aggregation instead of being first-wins with no population comparison.
  This is what makes a plain country name reach its country record.
- `REGION_ALIASES`: `"south america"` and `"north america"` changed from `region` to
  `continent`.
- A spot-check block asserts nine known answers (France, Cuba, Europe, Africa, Paris, Berlin,
  California, Georgia, Texas) and prints `REGRESSION` if the rule ever drifts.
- The "unverified ≥ 40%" note became ≥ 60%, since the expected rate is about 53%.

Validated before being written into the notebook: **64 of 64** names with known answers
resolve correctly — 23 countries, 12 US states, 20 world cities, 7 continents, one borough,
one district (Hollywood → neighborhood).

## 3. `notebooks/02_clean_cmu.ipynb` — code cell 15 (section 8, assembly)

| where | change |
|---|---|
| `kept = {...}` | `scale_type.get(p) != "unverified"` → `scale_type.get(p, UNVERIFIED) != UNVERIFIED`, so a name missing from `scale_type` is excluded rather than quietly kept |
| `places = [...]` | iterates `sorted(kept)` instead of the set, so the three JSON columns are written in a stable order and the file is byte-reproducible |
| `"location_types"` | `scale_type.get(p, "settlement")` → `scale_type[p]`; the silent fall-back to a 0.8 settlement is gone |

## 4. `notebooks/04_coefficient.ipynb`

| cell | change |
|---|---|
| 0 (markdown) | the claim that films with no spatial reference are excluded is replaced by the C = 0 rule, a statement that every table reports both readings, and the three silence rates |
| 8 | comparison rewritten: N, share with geography, mean and median for all films and for geographic films, then T/L/P both ways. Correlations are now computed on geographic films only, with the reason stated in a comment |
| 12 | `ranks()` returns average ranks, so tied scores share a rank |
| 13 | k-sweep prints `all/geo` for every k |

---

## 5. Effect

**Zero-geography films, measured** — already in `locality_scores.csv` (26,609 rows, was 18,674):

| corpus | N | has geography | C, all films | C, geographic only |
|---|---|---|---|---|
| Filmitalia | 3,751 | 64.4% | 0.184 | 0.285 |
| CMU (US) | 20,789 | 72.4% | 0.189 | 0.261 |
| Italian Wikipedia | 2,069 | 58.5% | 0.144 | 0.246 |

**Corrected scale typing, projected** — applying the new types to the places already in
`cmu_us_locations.csv` and re-scoring:

| | C, all films | C, geographic only | T, geographic only |
|---|---|---|---|
| current build | 0.189 | 0.261 | 0.246 |
| corrected types | **0.185** | **0.255** | **0.234** |

The correction is smaller than "23% of mentions" suggests because it pushes both ways —
countries and continents come down from 0.8–1.0 to 0.4 and 0.2, cities go up from 0.6 to 0.8
— and because the saturating transform compresses what is left.

This projection **understates** the real re-run slightly: it cannot include the 62 places
rescued from the unverified pool by reading all alternate names (Burundi, Cameroon, Czech
Republic, Latvia, Lithuania, Niger, Nigeria, Ho Chi Minh City and similar). All are countries
at weight 0.4, so the effect should be small but positive. Only two accepted places now
resolve to nothing at all: `HMS Bounty`, which is a ship, and `the Mariana Trench`.

Taken together, on all films the Italy/US difference disappears (Filmitalia 0.184 against a
projected CMU 0.185) and on geographic films the Italian lead widens (0.285 against 0.255).
The paratext/plot finding is untouched by either change.

---

## 6. Found, deliberately not changed

- **Person names in the CMU gazetteer** — `Chad` 182 mentions typed as a country, `Orville`
  103, `South` 103, `Tristan` 86, `White Fang` 30. This is gazetteer review, not code.
- **Two Italian places have no scale type** and fall back to 0.8: `Sud del Paese` (should be
  `generic_area`) and `Marte` — Mars, in *In vacanza su Marte*. Both live in the hand-reviewed
  `classifications.csv`, which is yours to edit.
- **Title bonus** ignores a place named in the title but absent from the body, and a place
  ending in punctuation can never match a title. Both are design questions, not defects.
- **Length confound**: zero-geography films are much shorter (CMU median 102 tokens against
  350). A minimum-length sensitivity check belongs beside the dual means.
- **Stale duplicates**: `.ipynb_checkpoints/cmu_cleaning_pipeline-checkpoint.ipynb` and
  `data/raw/.../cmu_cleaning_pipeline_v2.ipynb`. Deleting files needs your permission.
- **`reports/PIPELINE_OVERVIEW.md` and the Claude doc still carry the old numbers.** They
  should be updated once notebooks 02 and 04 have been re-run, not from the projection above.

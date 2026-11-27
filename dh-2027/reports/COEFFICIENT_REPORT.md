# Coefficient of locality: proposed revisions

Tested on `filmitalia_locations.csv` (3,751 synopses). All figures below are measured, not estimated.
Script: `/tmp/rev.py` logic, reproducible from `filmitalia_locations.csv` + `classifications.csv`.

---

## 1. The draft formula, element by element

For film *i*: **C = (T + L + P) / 3**

### T — toponymic explicitness
`T = (1-a) * min(1, nT / (N * qT)) + a * I_title`

| symbol | meaning | value in corpus |
|---|---|---|
| nT | toponym occurrences in the synopsis | mean 2.56 among films with any |
| N | synopsis length in tokens | median 144 |
| qT | 95th percentile of positive toponym density | 0.0375 |
| I_title | 1 if the title contains a toponym | true for 184 of 3,751 films |
| a | title weight | 0.20 |

### L — locative vocabulary
`L = min(1, nL / (N * qL))`

nL = occurrences of settlement terms (citta, quartiere, borgo...) plus natural-environment
terms (mare, montagna, campagna...). qL = 0.0288.

### P — persistence
`P = s_geo / s` — share of sentences containing at least one toponym or lexicon term.

### Measured behaviour of the draft
- mean 0.189, median 0.145, sd 0.196
- **1,307 films (35%) score exactly 0**
- correlations: C~P **0.93**, C~T 0.72, C~L 0.72
- T~L 0.13 (the two are genuinely independent — this part works)
- 17 films tie at maximum T, 85 at maximum L
- 1,199 films have <= 3 sentences, where P can only take the values 0, 0.33, 0.5, 0.67, 1

---

## 2. Proposed changes

### 2.1 Weight toponyms by scale (restores granularity)

The draft counts "Roma" and "Europa" identically, dropping the principle that was central to the
original proposal. `classifications.csv` already types 1,636 toponyms, with **100% token coverage**
of the corpus, across 12 categories. Replace the raw count nT with a weighted sum.

| type | n in gazetteer | weight | rationale |
|---|---|---|---|
| street, building, neighborhood | 48 / 206 / 97 | 1.00 | intra-urban, maximally local |
| settlement | 698 | 0.80 | the named town or city |
| valley, elevation, water, natural_area | 15 / 71 / 118 / 13 | 0.55 | sub-regional physical features |
| region, generic_area | 194 / 8 | 0.40 | administrative or symbolic area |
| nation | 159 | 0.20 | national scale |
| continent | 9 | 0.10 | supranational |

These weights are a parameter, not a finding. They should be stated as a modelling choice and
varied in the sensitivity analysis.

### 2.2 Make the title bonus scale-sensitive
Replace the binary I_title with the weight of the most local toponym in the title, so
*Miracolo a Palermo* (settlement, 0.80) outranks a title naming only a country (0.20).

### 2.3 Replace hard truncation with soft saturation
`min(1, x/q)` discards all ordering above the 95th percentile. Use instead

`sat(x) = x / (x + k)`, with k = median positive density (kT = 0.00680, kL = 0.00816)

so that a film at the median density scores 0.5, the function is strictly increasing, and no
two films are forced into a tie at the ceiling.

### 2.4 Shrink P for short texts
`P = (s_geo + M * p_bar) / (s + M)` with M = 3 pseudo-sentences and p_bar = 0.2054, the
corpus-wide share of geographic sentences. A one-sentence synopsis no longer jumps to 0 or 1 on
a single sentence; it is pulled toward the corpus mean in proportion to how little evidence it offers.

### 2.5 Weight the two lexicons differently
The original proposal ranked settlement vocabulary above environmental vocabulary. Applied here as
settlement 1.0, nature 0.7.

### 2.6 Report the index in two parts
36% of films make no spatial reference at all. Averaging them with the rest produces a number that
describes a bimodal population badly. Report (a) the share of films that say anything spatial, and
(b) the intensity among those that do.

### 2.7 Fix the thresholds before cross-corpus use
qT, qL, kT, kL and p_bar are all estimated from this corpus. An Italian C and a CMU C computed this
way are not comparable. For the US/Italy comparison, pool both corpora to estimate the parameters
once, or fix them a priori, and state which was done.

---

## 3. Results on the Filmitalia corpus

| | draft | revised |
|---|---|---|
| mean | 0.189 | 0.210 |
| median | 0.145 | 0.201 |
| sd | 0.196 | 0.168 |
| min / max | 0.000 / 1.000 | 0.006 / 0.755 |
| exact zeros | 1,307 (35%) | 0 |
| ties at max T / max L | 17 / 85 | 0 / 0 |
| C~T | 0.72 | 0.75 |
| C~L | 0.72 | 0.78 |
| C~P | **0.93** | **0.89** |
| T~L | 0.13 | 0.21 |

**Spearman(draft, revised) = 0.932.** The revisions change the shape of the distribution and remove
the ties and the zero spike, but they do not overturn the ranking. That is the desired outcome: the
draft was measuring something real, and the revisions make it better behaved rather than different.

### Short texts
For the 1,199 synopses of <= 3 sentences, P moves from 5 possible values to a continuous range of
0.103-0.603. The component is no longer dominated by sentence-count artefacts.

### Two-part view
- films with any spatial reference: 2,418 (64%), mean C = 0.308, median 0.297
- films with none: 1,333 (36%), mean C = 0.031 (the floor introduced by P shrinkage)

### Top 10 by revised C
| C (rev) | C (draft) | film | year | nT | weighted nT | nL | sentences |
|---|---|---|---|---|---|---|---|
| 0.755 | 0.946 | Lista civica di provocazione, San Gennaro | 2005 | 2 | 1.0 | 6 | 3 |
| 0.715 | 0.815 | Caracas | 2024 | 12 | 9.6 | 5 | 10 |
| 0.706 | 0.841 | Pane/Piazza delle Camelie | 2008 | 2 | 1.4 | 4 | 3 |
| 0.706 | 1.000 | Miracolo a Palermo | 2004 | 2 | 1.8 | 1 | 1 |
| 0.694 | 0.886 | Rapiniamo il Duce | 2022 | 6 | 3.5 | 5 | 7 |
| 0.690 | 0.933 | Tutti frutti | 2006 | 2 | 1.6 | 1 | 2 |
| 0.686 | 0.912 | Nostalgia | 2022 | 1 | 0.8 | 2 | 2 |
| 0.685 | 0.854 | Vedi Napoli e poi muori | 2006 | 8 | 6.5 | 5 | 7 |
| 0.671 | 0.842 | Capri-Revolution | 2018 | 3 | 1.7 | 5 | 5 |
| 0.668 | 0.658 | Suburra | 2015 | 7 | 5.6 | 3 | 6 |

### Effect of scale weighting
The films that lose most ground are exactly those whose only toponyms are nations or continents:
*la vita facile* (-1,510 rank positions, weighted/raw ratio 0.10), *Il terzo tempo* (-1,486, ratio
0.10), *L'uomo del grano* (-1,461, ratio 0.10), *Nordkapp*, *Radio West*, *Madame Luna* (ratio 0.20).
This is the intended behaviour: a film that mentions only "Africa" is no longer as localised as one
that names a quarter of Naples.

Note: the corresponding "largest gains" are an artefact. 1,307 films tie at exactly 0 in the draft,
so their relative order there is arbitrary, and any reshuffling among them is meaningless.

---

## 4. What the revisions do NOT fix

**P still dominates.** C~P falls only from 0.93 to 0.89. P is the one component that is neither
density-normalised nor saturated, so it carries most of the variance. Three options:
1. accept it, and rename the index to reflect that it mainly measures pervasiveness;
2. down-weight P explicitly (at weights T .45 / L .35 / P .20, C~P falls to 0.86 and the ranking
   barely moves: rho = 0.996 against equal weights);
3. drop P (rho = 0.951, C~P = 0.80) and treat it as a separate reported dimension.

**Weight sensitivity is low, and that is ambiguous.** Across five weightings, Spearman against equal
weights stays between 0.951 and 0.996. This looks like robustness but may equally indicate that the
components are too correlated for the weights to matter. The honest test is to report both the
rank stability and the inter-component correlations, as above.

**Occurrences are still not types.** Films average 2.56 toponym occurrences across 1.91 distinct
places. Naming one place five times and five places once remain indistinguishable, though they are
arguably opposite phenomena (rootedness vs. itinerary). A distinct-place count is already available
in the data if you want to separate them.

**The dwelling/movement axis is absent.** "Persistence" measures textual pervasiveness, not
stanzialita. If the index is meant to answer only "how much does this film place itself", that is
coherent, but it should be said explicitly, and the component renamed to avoid collision with the
existing balance index.

**No geographic anchoring.** L counts lexicon terms anywhere in the text, including metaphorical uses
("un mare di gente"). The anchoring constraint already used elsewhere in the pipeline is not applied
here.

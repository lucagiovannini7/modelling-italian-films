# How the locality coefficient is built

A plain-language guide to the project: what the measure is, how the data is prepared,
and what is still undecided.

---

## 1. What we are measuring

Most work on cinema and place asks *where* a film is set. We ask something different:
**how insistently does a film tell you where it is?**

Some films stake their identity on a place — you cannot describe them without naming it.
Others could happen anywhere. The locality coefficient puts that difference on a scale
from 0 to 1, so films and whole national cinemas can be compared.

We measure this on the **synopsis**: the short official description that presents a film
to the public. A synopsis has very little room, so whatever it mentions is a deliberate
choice. If it spends words on a place, that place matters to how the film presents itself.

---

## 2. The coefficient

Three things are measured on each synopsis and combined into one score between 0 and 1:

```
C = 0.5·T + 0.3·L + 0.2·P
```

Throughout, `N` is the number of word tokens in the synopsis and `s` its number of
sentences. Densities are passed through a saturating transform

```
sat(x) = x / (x + k),   k = 0.01
```

which keeps the result in [0, 1] and makes the first mentions count for much more than the
tenth. `k` is fixed in advance rather than estimated from the data, so an Italian and an
American score are directly comparable.

### T — naming (weight 0.5)

How densely the synopsis names actual places, counting smaller places for more. It carries
half the score because naming is the strongest thing a synopsis can do: it does not just
put the film somewhere, it says where.

```
T  = 0.8·sat(dT) + 0.2·w_title
dT = Σᵢ (mᵢ · wᵢ) / N
```

`mᵢ` is the number of times place *i* is mentioned in the text and `wᵢ` its scale weight:

| what is named | wᵢ |
|---|---|
| a street, a building, a neighbourhood | 1.0 |
| a town or city; a mountain, river or coast | 0.8 |
| a region | 0.6 |
| a country | 0.4 |
| a continent | 0.2 |

`w_title` is the largest scale weight among the places named in the title, matched on word
boundaries, and 0 if the title names none — a **maximum**, not a sum, so a title with two
places is not rewarded twice. The title share α = 0.20 is fixed a priori. Place names that
could not be confirmed in GeoNames are dropped before this is computed, not down-weighted.

### L — describing (weight 0.3)

Generic place-language — *quartiere*, *borgo*, *mare*, *campagna* — which makes a film feel
situated without saying where. A real claim, but weaker, so it counts less.

```
L  = sat(dL)
dL = (n_settlement + n_nature) / N
```

`n_settlement` and `n_nature` are counts of lemma-matched hits against two closed lexicons:
built-environment words (*quartiere*, *piazza*, *villaggio*) and natural-landscape words
(*mare*, *collina*, *bosco*). Lemma matching means *paesi* counts alongside *paese*.

### P — pervasiveness (weight 0.2)

Whether geography runs through the whole synopsis or appears once and disappears.

```
P = min(g / s, 1)
```

`g` is the number of sentences containing at least one retained toponym or at least one
lexicon hit; `s` is the total number of sentences. This is a plain share, with no saturating
transform: it is already bounded.

### Fixed constants

Every constant — the component weights 0.5 / 0.3 / 0.2, the saturation constant `k = 0.01`,
the title share `α = 0.20` and the scale weights — is set in advance from the theory rather
than calculated from the corpus. Nothing is pooled or percentile-normalised, which is what
makes the measure corpus-independent. Films with no toponym and no lexicon hit are excluded
rather than scored zero, since a film that says nothing geographic is a different case from
one that says something faint.

---

## 3. The corpora

| corpus | what it is | films scored |
|---|---|---|
| **Filmitalia** | official synopses, Italy's institutional film database | 2,417 |
| **Italian Wikipedia** | plot summaries of the same films, written by the public | 1,211 |
| **CMU** | plot summaries of US films, from English Wikipedia | 15,046 |

The first two let us compare how a film presents *itself* with how the public retells it.
The third adds a different national cinema.

---

## 4. The pipeline, step by step

### Notebook 1 — assemble the American corpus

The CMU corpus is a published research dataset: 42,207 plot summaries taken from English
Wikipedia in 2012, plus a separate file of film records.

The two are joined on an identifier, so each summary gains a title, a year and a list of
production countries. Two things are then looked up from Wikidata, the public database
behind Wikipedia: a permanent identifier for each film, and its director, neither of which
the original dataset carries.

Finally the corpus is narrowed to films with the United States among their production
countries — **20,789 of them**. Co-productions are kept, so a US–French film counts.

### Notebook 2 — clean the American texts and find the places

**Cleaning.** The summaries were copied out of Wikipedia in 2012 and still carried
fragments of web code — footnote markers, link brackets, template tags. These were removed
from **4,668 summaries**. About 2% keep a stray fragment, which is noted rather than
silently tolerated.

**Reading.** Software reads every summary and proposes candidate place names. It produced
**14,678 distinct candidates** across the corpus. It is not reliable on its own: it reads
character names as cities, picks up events and film titles, and invents entries that are
not places at all.

**Review.** Every candidate is sorted into one of four groups. Candidates are reviewed in
order of how often they appear, so effort goes where it affects the results.

| verdict | share of all mentions |
|---|---|
| a real place | 52% |
| a person's name | 40% |
| neither a place nor a person | 6% |
| an invented place | 1% |

**Establishing size.** Accepted names are looked up in GeoNames, a public geographic
database of 8.3 million entries, which says whether each is a street, a town, a region or
a country. This is what the scale weighting needs. A handful of real macro-regions that
GeoNames does not list — *North Africa*, *Southeast Asia* — are supplied from a short
hand-written list.

**Discarding what cannot be confirmed.** A name GeoNames cannot confirm is not counted.
This is how invented places are excluded, since *Megaville* and *Radiator Springs* appear
in no gazetteer. It removes about **12% of mentions**. Just over half the distinct *names*
go, but they carry only 8% of the *mentions* — the discarded set is a long tail of strings
appearing once or twice, while the frequent, real places are all retained.

**Counting.** The software decides *which* places a film contains; it does not decide *how
often*. It tends to tag the first mention of a city and ignore later ones, undercounting by
about 11%. So each accepted place is counted again directly against the text. Longer names
take precedence, so *New Mexico* is not also counted as a mention of *Mexico*.

### Notebook 3 — read the Italian texts the same way

The Italian place list was built earlier, with human checking, and is **not** regenerated:
redoing it automatically would throw that work away. The place-finding software is
therefore switched off here, and the existing list is used to locate places in the text.

What this notebook does do is measure the mechanical things — how many words, how many
sentences, which word forms — using the same software and settings as the American side.
Without this, a difference between Italy and America might only reflect two different ways
of counting words. It also catches word forms the earlier method missed: *paesi* as well
as *paese*.

### Notebook 4 — calculate the coefficient

Applies the formula to all three corpora, from a single piece of code, so the three sets of
figures cannot drift apart. Films that mention no place at all are left out rather than
scored zero, since they are a different case from films that mention a place faintly.
It also reports how much the ranking would change under different weightings.

---

## 5. What came out

| corpus | score |
|---|---|
| Filmitalia (official Italian synopses) | **0.285** |
| CMU (American plot summaries) | **0.261** |
| Italian Wikipedia (plot summaries) | **0.246** |

The clearest result is not the national comparison but the **Italian one**: a film's own
official synopsis is markedly more locative than the public's retelling of the same film
(0.285 against 0.246). The gap between the two *kinds of text* is larger than the gap
between the two *countries*. This supports the starting idea — that an official synopsis is
a positioning document, and saying where a film belongs is part of that work.

Films scoring highest are recognisable: *Miracolo a Palermo*, *Vedi Napoli e poi muori*,
*A Tor Bella Monaca non piove mai*, *Last Exit to Brooklyn*, *Wichita*.

---

## 6. Still outstanding

**Pervasiveness carries more influence than its weight suggests.**
It is set to count for a fifth, but because it partly re-counts the same mentions the other
two components measure, it ends up driving the result more than naming does. The scores are
not wrong, but the published description should say this rather than leave a reader to find
it.

**About half the American place names could not be confirmed (53% were).**
This number looks alarming and mostly is not: the unconfirmed names carry only 8% of
mentions, and the largest of them are invented — *Megaville*, *Radiator Springs*, *the
Krusty Krab*. Genuine losses are real but unlisted locations: hotels, shops, numbered
streets, which a geographic gazetteer does not catalogue either.

**The two place lists were checked to different standards.**
The Italian list was reviewed by a person with software assistance. The American list was
sorted automatically and is about 85% accurate, with the errors concentrated in rarely
mentioned names. This should be stated in any publication.

**Italian word counts no longer match the earlier conference paper.**
The Italian texts are now read with the same procedure as the American ones, which catches
word forms the earlier method missed. Figures will therefore differ slightly from the
published version. The original is preserved unchanged in the `aiucd-2026` folder.

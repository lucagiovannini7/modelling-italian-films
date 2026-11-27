# Measuring Cinematic Locality: A Computational Approach to Film Paratexts

## Introduction

Building on an interest in the regional geographies of Italian cinema and an ambition to
experiment with computational approaches in film studies, this contribution outlines a
possible measure of cinematic locality.

It develops from an experimental study of an unconventional corpus of official Italian film
synopses, understood as editorial epitexts (Genette 1987): short texts that, while
describing films, also contribute to selectively shaping their public identity and
positioning. In previous work (Savi and Giovannini 2026) we analysed 3,751 synopses of films
released between 2000 and 2025; extracting and classifying place names and geographical
vocabularies, we reconstructed hierarchies of territorial visibility, scales of
localisation, and ways of "inhabiting" narrative space.

Having investigated where and how Italian cinema inhabits space, a third question remains:
how much? How intensely do films choose to identify and position themselves geographically?

## Operationalising locality

We do not quantify an intrinsic property of places, but treat locality as a phenomenological
quality, culturally produced rather than naturally given (Appadurai 1996), consistent with a
humanistic understanding of place as a subjective structuring of space (Lando 1993).

Cinema is therefore not a domain in which locality is found, but one of the practices
producing it: naming makes places recognisable, representation inscribes them in a
geographical-cultural imaginary. In paratexts, the selection of places serves both a film's
recognisability and the circulation of particular representations. Extending Conley's
*locational imaging* (2007) to paratextual discourse, we read these references as acts of
spatial positioning.

## A locality index

We therefore propose an index of locality: the intensity with which films make their
geographical positioning explicit in their public presentation. Taking official synopses as
devices of paratextual identification, we operationalise it through three observable
features: **toponymic explicitness (T)**, the density and geographical specificity of named
places; **locative vocabulary (L)**, generic references to settlements and natural
environments; and **persistence of localisation (P)**, how consistently geographical
references recur throughout the text.

**C = 0.5·T + 0.3·L + 0.2·P**

T weights each toponym by scale — 1.0 street, building or neighbourhood; 0.8 town, city or
natural feature; 0.6 region; 0.4 country; 0.2 continent — with a bonus when a place is named
in the title, which speaks for a whole film rather than a scene. L counts generic place-
language against two lemma lists. P is the share of sentences carrying any geographical
reference. Constants are fixed in advance rather than estimated, so scores from different
corpora remain comparable; films saying nothing geographical score 0 rather than being set
aside.

Taken together, they offer a comparative measure of paratextual localisation.

## Implementation

We test the index on three corpora: the two Italian ones from Savi and Giovannini 2026 —
official Filmitalia synopses (3,751 films) and Italian Wikipedia plot summaries of the same
titles (2,069) — plus a comparative English-language corpus, the 20,789 US productions
within the CMU Movie Summary Corpus (Bamman et al. 2013), Wikipedia plot summaries with
Freebase metadata. The first pair opposes institutional self-presentation to public
retelling; the third asks whether the measure travels.

Texts are processed with spaCy; candidate toponyms come from named-entity recognition,
reviewed manually and with LLM assistance for Italian and by rule for CMU, then typed by
scale against GeoNames. Names no gazetteer confirms, largely invented places, are discarded.
Code and notebooks: [repository link].

| corpus | any geography | T | L | P | C (all films) | C (localising) |
|---|---|---|---|---|---|---|
| Filmitalia (paratext) | 64.4% | 0.272 | 0.302 | 0.292 | 0.184 | 0.285 |
| Italian Wikipedia (plots) | 58.5% | 0.220 | 0.271 | 0.273 | 0.144 | 0.246 |
| CMU (US plots) | 72.4% | 0.235 | 0.292 | 0.253 | 0.185 | 0.256 |

T, L, P: means over localising films; C is given both ways.

## Discussion

- Official synopses are more locative than public retellings of the same films (0.285 vs
  0.246); the gap between text *types* exceeds that between *national cinemas*, supporting
  the synopsis as a positioning device.
- Whether a film says anything geographical is itself a finding: four in ten Italian
  Wikipedia plots do not.
- Conditioning on films that localise reverses the national comparison: both readings must
  be reported.
- T and L correlate negatively in all three corpora (−0.15 to −0.31): naming and describing
  are alternative strategies, not a single underlying intensity.
- Rankings are robust: Spearman ≥ 0.98 across weightings, ≥ 0.91 across k.

## Limitations and outlook

The measure reads paratexts, not films; gazetteer quality differs between corpora; silence
correlates with brevity, so part of the zero rate reflects opportunity, not choice; scale
weights are conventions, not estimates; and P's influence exceeds its declared weight, since
it re-counts references the other components measure. Next: pairwise comparison on common
films, diachronic analysis, and the regional question that motivated the project.

## References

Appadurai, A. (1996). *Modernity at Large: Cultural Dimensions of Globalization*.
Minneapolis: University of Minnesota Press.

Bamman, D., O'Connor, B., and Smith, N. A. (2013). "Learning Latent Personas of Film
Characters." *Proceedings of ACL 2013*, 352–361.

Conley, T. (2007). *Cartographic Cinema*. Minneapolis: University of Minnesota Press.

Genette, G. (1987). *Seuils*. Paris: Seuil. [It. transl. *Soglie. I dintorni del testo*,
Torino: Einaudi, 1989.]

Lando, F. (ed.) (1993). *Fatto e finzione. Geografia e letteratura*. Milano: Etas.

Savi, M., and Giovannini, H.-J. (2026). [AIUCD 2026 contribution — full details to be
added.]

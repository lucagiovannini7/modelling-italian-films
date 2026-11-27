# Manual fixes to implement

Source file: `filmitalia_geocoded.csv` (3,762 rows). Derived: `filmitalia_locations.csv` (3,751),
`wikipedia_locations.csv` (2,069). Regenerate the derived files with `make_portable.py` after fixing.

## 1. Wikidata mis-reconciliation — 18 films, 9 shared IDs

Two distinct films matched to one Wikidata item. At least one film per pair carries the WRONG
Wikipedia plot, which has already gone through the NER pipeline.

| Wikidata ID | Film A | Film B |
|---|---|---|
| Q86663262 | Tuttapposto (2019, Costantino) | Tuttapposto (2001, Bertini) |
| Q85861786 | Detective per caso (2018, Romano) | Detective per caso (2000, Paoli) |
| Q60171953 | Amanda (2022, Cavalli) | Amanda (2023, Bendinelli) |
| Q188384 | Orlando (2022, Vicari) | Orlando (2009, Ottaviano) |
| Q118188956 | Io e mio fratello (2021, Cocco) | Io e mio fratello (2022, Lucini) |
| Q3602931 | A luci spente (2004, Ponzi) | Luci spente (2015, Lomazzi) |
| Q1056740 | Romanzo Criminale (2005, Placido) | Roma criminale (2013, Petrazzi) |
| Q3794226 | Il giorno in piu (2011, Venier) | One More Day (2014, Preti) |
| Q22058868 | Assolo (2015, Morante) | Assolo (2014, Piccolo) |

Action: decide which film owns the item; clear `wikidata_id`, `wikipedia_url`,
`wikipedia_summary`, `locations_wiki`, `coordinates_wiki` on the other.

## 2. Coordinate / location length mismatch — 59 rows

`locations_*` and `coordinates_*` have different lengths, so pairing by position is misaligned
for every item after the gap. Affects 59 distinct films.
Examples: 102721 (syn 2/1), 110647 (syn 3/2), 113374 (wiki 4/3), 129856 (syn 3/2), 133185 (wiki 5/4).

Action: re-geocode those rows, or drop the coordinate list and keep the names.
Note: the portable CSVs carry no coordinates, so this does not affect them.

## 3. Wrong-continent geocoding — individual cases

Confirmed errors found by inspection:
- `Vulture` -> [40.497, 74.912] (Indian Ocean). Correct is ~[40.95, 15.64]. Film 100193.
- `Paesi Baschi` -> [39.77, 78.54] (China). Correct is ~[43.0, -2.6].
- `liceo classico Parini` -> [30.52, 80.57] (Himalaya). It is in Milan. Film 113374.
- `San Miniato al Tedesco` -> [11.27, -74.19] (Colombia). It is in Tuscany.
- `Via Veneto` -> [41.39, 2.14] (Barcelona). Ambiguous, but Rome is intended.
- `Santa Maria delle Azzorre` -> [10.68, -74.97] (Colombia).
- `Monte Meru` -> [20.73, -100.44] (Mexico).

510 distinct names geocode outside the Italy box; most are legitimately foreign, so this list
is NOT exhaustive. Action: review the 510 by hand, or restrict Nominatim with a country hint
and re-run, then diff against the current values.

## 4. Six films in Wikipedia file but not Filmitalia file

Their Filmitalia `synopsis` field is empty (length 0), so they are absent from
`filmitalia_locations.csv`. Any join must be a FULL OUTER join, not a left join.

27978 Nel cuore della notte (2002) | 31874 Ti piace Hitchcock? (2005) |
36191 The Wind that Shakes the Barley (2006) | 50404 Orlando (2009) |
52934 Les herbes folles (2009) | 57073 Diciottanni (2010)

Note: 50404 is also half of the Q188384 duplicate pair (item 1).

## 5. Corpus definition

Three of the six above are not Italian productions (Ken Loach, Alain Resnais).
Action: state Filmitalia's operational definition of "Italian film", or filter explicitly.
This is the placeholder `((_______))` in the AIUCD submission.

## 6. Unusable column

`genre` is filled for 46 of 3,762 rows, all with the single value "animazione".
Action: do not use. The planned per-genre breakdown of the locality coefficient is not possible
from this source.

## 7. Recoverable Wikipedia coverage (optional)

- 297 films have a `wikidata_id` but no `wikipedia_summary`
- 141 films have a `wikipedia_url` but no `wikipedia_summary`

Action: re-scrape if higher Wikipedia coverage is wanted. Current coverage is 2,069 of 3,762.

## Not a defect

Empty `locations` (`[]`) is a real value, not missing data: the text was processed and contains
no place reference. Filmitalia 1,884 of 3,751; Wikipedia 1,180 of 2,069. Keep these rows.

# -*- coding: utf-8 -*-
"""The coefficient of locality — the single implementation.

    C = 0.5·T + 0.3·L + 0.2·P

T  naming        0.8 · dT/(dT+k) + 0.2 · w_title,  dT = (Σ w(τ)) / N
L  describing    dL/(dL+k),                        dL = (n_settlement + n_nature) / N
P  pervasiveness sentences containing a reference / total sentences

w(τ) is the scale weight of a toponym, N the token count excluding punctuation, and
k = 0.01 a constant fixed in advance — so the index is absolute and scores computed on
different corpora are directly comparable.

Every film with a readable synopsis is scored. A film with no toponym and no lexicon
hit scores C = 0 — the value the formula actually gives — and is flagged has_geo=False,
so results can be reported both over all films and over geographic films only. Nothing
is silently dropped.

Input: any corpus file carrying the enriched schema, i.e. the columns
locations, mentions, location_types, n_settlement, n_nature, n_tokens, n_sents, n_sents_geo
(notebook 02 for CMU, notebook 03 for the Italian corpora).

    python src/coefficient.py            score every corpus found, write locality_scores.csv
"""
from __future__ import annotations

import csv, json, re, statistics as st, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import CMU_US, FILMITALIA_ENR, WIKIPEDIA_ENR, LOCALITY_SCORES

csv.field_size_limit(10 ** 7)

# --------------------------------------------------------------------------- parameters
WEIGHTS = {"T": 0.5, "L": 0.3, "P": 0.2}
K       = 0.01      # saturation: one weighted point per 100 tokens scores 0.5
ALPHA   = 0.20      # share of T carried by the title

# Scale type -> weight, in five tiers. The Italian types come from classifications.csv,
# the CMU types from GeoNames feature codes; both vocabularies map onto the same tiers.
W_SCALE = {
    "street": 1.0, "building": 1.0, "neighborhood": 1.0,           # 1.0
    "settlement": 0.8,                                              # 0.8 town or city
    "natural": 0.8, "water": 0.8, "elevation": 0.8,                 # 0.8 mountain, river, coast
    "valley": 0.8, "natural_area": 0.8,
    "region": 0.6, "generic_area": 0.6,                             # 0.6
    "nation": 0.4,                                                  # 0.4
    "continent": 0.2,                                               # 0.2
    # "unverified" is deliberately NOT listed. Notebook 02 drops places GeoNames cannot
    # confirm, so the tier should never appear; if EXCLUDE_UNVERIFIED is ever turned off
    # they fall to DEFAULT_W and are reported by the unrecognised-type counter instead of
    # being absorbed silently.
}
DEFAULT_W = 0.8     # unknown or missing type: treat as a settlement

REQUIRED = ("locations", "mentions", "location_types",
            "n_settlement", "n_nature", "n_tokens", "n_sents", "n_sents_geo")


# --------------------------------------------------------------------------- components
def sat(x: float, k: float | None = None) -> float:
    """Saturating transform onto [0,1). x = k gives 0.5; strictly increasing, no ceiling.

    k is read from the module at call time, not bound as a default argument, so a
    sensitivity sweep can set `coefficient.K = ...` and have it take effect.
    """
    if k is None:
        k = K
    return x / (x + k) if (x + k) > 0 else 0.0


def title_weight(title: str, places, types) -> float:
    """Weight of the most local place named in the title; 0 if none.

    Matches on word boundaries: a substring test counts 'Roma' inside 'Romanzo Criminale'
    and 'Sicilia' inside 'Sicilian Ghost Story' (7 false positives in 110 hits on the
    Italian corpus). Max, not sum, so T stays bounded by 1.
    """
    if not title:
        return 0.0
    low = title.lower()
    best = 0.0
    for place, typ in zip(places, types):
        if not place:
            continue
        if re.search(r"\b" + re.escape(place.lower()) + r"\b", low):
            best = max(best, W_SCALE.get(typ, DEFAULT_W))
    return best


def score_row(r: dict, unknown: Counter | None = None) -> dict:
    """Score one film.

    A film with no toponym and no lexicon hit is NOT dropped: dT = dL = 0 and no
    sentence carries a reference, so the formula gives C = 0 and that is what is
    returned, with has_geo=False. Excluding such films would make every mean
    conditional on "films that localise at all", which is a different quantity and
    is not comparable across corpora that fall silent at different rates.
    """
    places   = json.loads(r["locations"])
    mentions = json.loads(r["mentions"])
    types    = json.loads(r["location_types"])
    if not (len(places) == len(mentions) == len(types)):
        raise ValueError(
            f"work_id {r.get('work_id')}: locations/mentions/location_types have lengths "
            f"{len(places)}/{len(mentions)}/{len(types)} — rebuild the file")

    def _int(field, allow_blank=True):
        """Parse a count column. Blank is 0 for tallies, but never for a denominator."""
        v = str(r.get(field, "")).strip()
        if v == "":
            if allow_blank:
                return 0
            raise ValueError(
                f"work_id {r.get('work_id')}: column {field!r} is empty, but it is a "
                f"denominator — rebuild the file with notebook 02 or 03")
        try:
            return int(v)
        except ValueError:
            raise ValueError(
                f"work_id {r.get('work_id')}: column {field!r} is {v!r}, expected an "
                f"integer — rebuild the file with notebook 02 or 03") from None

    n_set, n_nat = _int("n_settlement"), _int("n_nature")
    has_geo = bool(places) or (n_set + n_nat) > 0

    if unknown is not None:
        for t in types:
            if t not in W_SCALE:
                unknown[t or "(empty)"] += 1

    N = _int("n_tokens", allow_blank=False)
    s = _int("n_sents",  allow_blank=False)
    if N <= 0 or s <= 0:
        raise ValueError(
            f"work_id {r.get('work_id')}: n_tokens={N}, n_sents={s} — a film cannot have "
            f"an empty synopsis here; rebuild the file with notebook 02 or 03")

    dT = sum(m * W_SCALE.get(t, DEFAULT_W) for m, t in zip(mentions, types)) / N
    dL = (n_set + n_nat) / N

    T = (1 - ALPHA) * sat(dT) + ALPHA * title_weight(r.get("title", ""), places, types)
    L = sat(dL)
    g = _int("n_sents_geo")
    if g > s:
        raise ValueError(
            f"work_id {r.get('work_id')}: n_sents_geo={g} exceeds n_sents={s}, so the two "
            f"were counted against different sentence splits — rebuild the file")
    P = g / s

    return {
        "work_id": r.get("work_id", ""), "title": r.get("title", ""), "year": r.get("year", ""),
        "has_geo": has_geo,
        "T": T, "L": L, "P": P,
        "C": WEIGHTS["T"] * T + WEIGHTS["L"] * L + WEIGHTS["P"] * P,
        "n_places": len(places), "n_mentions": sum(mentions),
        "n_tokens": N, "n_sents": s,
    }


def load_corpus(path):
    """Read a corpus file once and validate its schema. Returns the rows."""
    path = Path(path)
    rows = list(csv.DictReader(path.open(encoding="utf-8-sig", newline="")))
    if not rows:
        raise RuntimeError(f"{path.name} is empty")
    missing = set(REQUIRED) - set(rows[0])
    if missing:
        raise RuntimeError(
            f"{path.name} lacks {sorted(missing)} — run notebook 02 (CMU) or 03 (Italian) first")
    return rows


def score_rows(rows, progress=None):
    """Score already-loaded rows. Lets a parameter sweep avoid re-reading large files."""
    unknown = Counter()
    it = progress(rows) if progress else rows
    return [x for x in (score_row(r, unknown) for r in it) if x is not None], unknown


def score_corpus(path, progress=None):
    """Read and score a corpus file. Returns (rows_read, scored, unknown_type_counter)."""
    rows = load_corpus(path)
    scored, unknown = score_rows(rows, progress)
    return rows, scored, unknown


def describe(scored):
    """Both readings of a corpus: over every film, and over geographic films only.

    all_*   includes films that score C = 0 because they carry no geographic reference.
    geo_*   is conditional on carrying one, i.e. the old behaviour.
    share_geo is a result in its own right: how often a corpus localises at all.
    """
    C_all = [d["C"] for d in scored]
    geo   = [d for d in scored if d["has_geo"]]
    C_geo = [d["C"] for d in geo]
    out = {
        "n_all": len(scored), "n_geo": len(geo),
        "share_geo": len(geo) / len(scored) if scored else 0.0,
        "all_mean": st.mean(C_all) if C_all else 0.0,
        "all_median": st.median(C_all) if C_all else 0.0,
        "all_sd": st.pstdev(C_all) if C_all else 0.0,
        "geo_mean": st.mean(C_geo) if C_geo else 0.0,
        "geo_median": st.median(C_geo) if C_geo else 0.0,
        "geo_sd": st.pstdev(C_geo) if C_geo else 0.0,
    }
    for k in ("T", "L", "P"):
        out[f"all_{k}"] = st.mean(d[k] for d in scored) if scored else 0.0
        out[f"geo_{k}"] = st.mean(d[k] for d in geo) if geo else 0.0
    return out


def summarise(name, rows, scored, unknown):
    d = describe(scored)
    print(f"\n{name}")
    print(f"  films in file {len(rows):,} | scored {d['n_all']:,} "
          f"| with a geographic reference {d['n_geo']:,} ({d['share_geo']:.1%})")
    print(f"  C  all films      mean {d['all_mean']:.3f}  median {d['all_median']:.3f}  "
          f"sd {d['all_sd']:.3f}")
    print(f"  C  geographic only mean {d['geo_mean']:.3f}  median {d['geo_median']:.3f}  "
          f"sd {d['geo_sd']:.3f}")
    print("     " + "  ".join(f"{k} {d['all_'+k]:.3f}/{d['geo_'+k]:.3f}" for k in ("T", "L", "P"))
          + "   (all/geographic)")
    if len(rows) != d["n_all"]:
        print(f"  !! {len(rows) - d['n_all']:,} rows could not be scored at all")
    if unknown:
        tot = sum(unknown.values())
        print(f"  !! {tot:,} place entries had an unrecognised scale type "
              f"(scored as {DEFAULT_W}): {dict(unknown.most_common(6))}")


CORPORA = {
    "Filmitalia (IT paratext)": FILMITALIA_ENR,
    "Wikipedia (IT plots)":     WIKIPEDIA_ENR,
    "CMU (US plots)":           CMU_US,
}
OUT_COLS = ["corpus", "work_id", "title", "year", "has_geo", "T", "L", "P", "C",
            "n_places", "n_mentions", "n_tokens", "n_sents"]


def write_scores(results, out=None):
    out = Path(out or LOCALITY_SCORES)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OUT_COLS); w.writeheader()
        for name, scored in results.items():
            for d in sorted(scored, key=lambda x: -x["C"]):
                w.writerow({"corpus": name, **{k: d.get(k, "") for k in OUT_COLS if k != "corpus"}})
    return out


def main():
    results = {}
    for name, path in CORPORA.items():
        if not Path(path).exists():
            print(f"SKIP {name}: {Path(path).name} not found"); continue
        rows, scored, unknown = score_corpus(path)
        results[name] = scored
        summarise(name, rows, scored, unknown)
    if results:
        out = write_scores(results)
        print(f"\nwritten {out}: {sum(len(v) for v in results.values()):,} rows")


if __name__ == "__main__":
    main()

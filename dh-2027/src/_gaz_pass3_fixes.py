# -*- coding: utf-8 -*-
"""Third pass: correct errors found by inspecting the output of passes 1-2."""
import csv, re, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paths import GAZ_REVIEW
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else GAZ_REVIEW

# --- real historical places I had wrongly listed as non-places
TO_PLACE = {"jericho","sparta","babylon","pompeii","carthage","transylvania","springfield",
            "salem","abbey","alamo","vatican","atlantis","timbuktu","shangri-la"}
# --- Troy/Paradise/Eden: real somewhere, but in this corpus overwhelmingly name or metaphor
TO_PERSON = {"troy","grand duke","the grand duke","slick","easter bunny","the easter bunny",
             "duke","sultan","king louis","prince","princess","baron","colonel","sarge",
             "doc","pops","granny","grandpa","grandma","mama","papa"}
# --- celestial bodies: not terrestrial places. A deliberate decision, see note.
TO_OTHER  = {"earth","mars","jupiter","saturn","venus","mercury","neptune","pluto","titan",
             "the moon","moon","the sun","sun","krypton","space","outer space","the galaxy"}
# --- clearly fictional, keep
STAY_FICTIONAL = {"gotham","gotham city","narnia","wonderland","oz","the emerald city","arkham",
                  "neverland","camelot","mordor","middle-earth","hogwarts","bedrock","el dorado",
                  "metropolis","smallville","skynet","pandora","the daily planet","sesame street"}

# FAC rows that are not facilities at all: titles, animals, nicknames
FAC_NOT_PLACE = re.compile(r"^(the\s+)?(grand\s+duke|easter\s+bunny|slick|king|queen|duke|"
                           r"prince|princess|doctor|professor|captain|general|colonel)$", re.I)

rows = list(csv.DictReader(SRC.open(encoding="utf-8-sig", newline="")))
changed = Counter()
for r in rows:
    s = re.sub(r"['’]s$", "", r["surface"].strip())
    low = s.lower(); bare = re.sub(r"^the\s+", "", low)
    old = r["verdict"]
    if bare in STAY_FICTIONAL or low in STAY_FICTIONAL:
        r["verdict"] = "fictional"
    elif bare in TO_OTHER or low in TO_OTHER:
        r["verdict"] = "other"
    elif bare in TO_PERSON or low in TO_PERSON:
        r["verdict"] = "person"
    elif bare in TO_PLACE or low in TO_PLACE:
        r["verdict"] = "place"
    elif r["label"] == "FAC" and FAC_NOT_PLACE.match(low):
        r["verdict"] = "person"
    if r["verdict"] != old:
        changed[f"{old} -> {r['verdict']}"] += 1

with SRC.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("corrections applied:")
for k, v in changed.most_common(): print(f"   {k:24s} {v}")
total = sum(int(r["n_mentions"]) for r in rows)
mv = Counter()
for r in rows: mv[r["verdict"]] += int(r["n_mentions"])
print("\nfinal distribution (mentions):")
for k, v in mv.most_common(): print(f"   {k:10s} {v:,}  ({100*v/total:.1f}%)")
tv = Counter(r["verdict"] for r in rows)
print("\nfinal distribution (types):")
for k, v in tv.most_common(): print(f"   {k:10s} {v:,}")
print("\nall rows have a verdict:", all(r["verdict"].strip() for r in rows))

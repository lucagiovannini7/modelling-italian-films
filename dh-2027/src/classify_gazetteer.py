# -*- coding: utf-8 -*-
"""Assign a verdict to every row of gazetteer_review.csv.

Four passes, applied in this order. Each was written after inspecting the output of the
previous one, so the order is part of the method and is enforced here rather than left to
whoever runs it.

  1. _gaz_pass1_lists  curated countries, states, cities, regions, landmarks, fictional places
  2. _gaz_pass2_rules  place-shaped patterns, given names, surname shapes, label defaults
  3. _gaz_pass3_fixes  corrections for errors found by sampling the output of pass 2
  4. _gaz_pass4_tail   suffix rules and ~400 extra place names for the long tail

Accuracy, measured on two mention-weighted samples: about 15% of TYPES are misclassified,
concentrated almost entirely in items with fewer than five mentions; the frequent head was
correct in both samples. The top 300 types carry 51% of all mentions.

    python src/classify_gazetteer.py             run all four passes
    python src/classify_gazetteer.py --restore   reset from the .bak, then run them

Pass 1 writes gazetteer_review.csv.bak on first run; --restore copies it back, so the whole
sequence is reproducible after editing any list.
"""
import shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from paths import GAZ_REVIEW, GAZ_BACKUP

PASSES = ["_gaz_pass1_lists.py", "_gaz_pass2_rules.py",
          "_gaz_pass3_fixes.py", "_gaz_pass4_tail.py"]

def main():
    missing = [p for p in PASSES if not (HERE / p).exists()]
    if missing:
        sys.exit("missing pass module(s): " + ", ".join(missing))
    if "--restore" in sys.argv:
        if not GAZ_BACKUP.exists():
            sys.exit(f"no backup at {GAZ_BACKUP}")
        shutil.copy(GAZ_BACKUP, GAZ_REVIEW)
        print(f"restored {GAZ_REVIEW.name} from backup\n")
    if not GAZ_REVIEW.exists():
        sys.exit(f"{GAZ_REVIEW} not found - run notebooks/02_clean_cmu.ipynb first")
    for i, p in enumerate(PASSES, 1):
        print(f"=== pass {i}: {p} ===")
        r = subprocess.run([sys.executable, str(HERE / p), str(GAZ_REVIEW)],
                           capture_output=True, text=True)
        print(r.stdout.rstrip())
        if r.returncode != 0:
            print(r.stderr[-2000:]); sys.exit(f"pass {i} failed")
        print()
    print("all passes complete ->", GAZ_REVIEW)

if __name__ == "__main__":
    main()

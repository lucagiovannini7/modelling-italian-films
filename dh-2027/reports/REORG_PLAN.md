# Reorganisation plan — rev. 2, November 2026

Goal: a reviewer clones the repository, reads one page, and recomputes the figures in Table 1
of the abstract without downloading 1.9 GB or guessing which of five reports is current.

**Ground truth is the final DH2027 abstract.** Where the repository and the abstract disagree
on a name, a number or a claim, the abstract wins and the repository changes. Rev. 1 of this
plan predated the abstract and is superseded.

Status: **done**, **needs approval**, or **proposed**.

---

## A. Align the repository with the abstract — **done, ready to install**

The abstract settled four things the repository still contradicts.

| | abstract | repository says |
|---|---|---|
| name of the measure | `LocIndex`, an **index of locality** | "locality coefficient", symbol `C` |
| the formula | `LocIndexᵢ = 0.5·Tᵢ + 0.3·Lᵢ + 0.2·Pᵢ` | `C = 0.5·T + 0.3·L + 0.2·P` |
| component names | toponymic explicitness · locative vocabulary · persistence of localisation | naming · describing · pervasiveness |
| headline table | share with a reference, T, L, P, LocIndex — conditional only | both means, "coefficient" column |

Rewritten accordingly, and compressed hard: `README.md` (root, 1,400 → 150 words),
`dh-2027/README.md` (1,400 → 620), `dh-2027/data/README.md` (600 → 300).

Two things the READMEs keep that the abstract drops, deliberately. The **all-films means**
(0.184 / 0.144 / 0.185) are named once, because `locality_scores.csv` carries `has_geo` and a
reviewer who computes an unconditional mean must be able to reconcile it. And the **saturating
transform** is stated, because the code has a `k` that the abstract never mentions; leaving it
undocumented in the repository too would make it look hidden rather than simply cut for length.

Also pending in the code: `src/coefficient.py` still names the measure `C` throughout. The
rename to `LocIndex` is cosmetic but touches the CSV header, so it should happen in one commit,
with `docs/METHOD.md` and the README updated in the same change.

## B. Blocking problems — **needs approval**

### B1. Nothing is committed, and `.gitignore` arrived only now

`git status` still shows ten tracked files deleted from the root and `aiucd-2026/` and
`dh-2027/` untracked: the move was made on disk and never recorded, so a clone today gets the
old flat layout. The `.gitignore` is now in place (see B2), so:

```bash
git add -A
git status          # confirm moves show as R (rename), not D + A
git commit -m "Reorganise into aiucd-2026/ (published) and dh-2027/ (active)"
```

### B2. `.gitignore` — **installed**

Excludes `data/raw/` and `data/interim/` (1.9 GB), the `.jsonl` duplicates, `__pycache__`,
`.ipynb_checkpoints`, `.bak` and OS droppings. Verified: nothing git would now track exceeds
GitHub's 50 MB warning threshold.

It deliberately **keeps** `data/processed/*.csv`, ~60 MB. That single decision is the largest
reduction in reviewer effort here: with those files, Table 1 reproduces straight after cloning.
If 60 MB is too much, the fallback is Git LFS for `cmu_us_locations.csv`, which is 43 MB of it.

### B3. Two contradictory definitions of the formula

`reports/COEFFICIENT_REPORT.md` documents the **superseded draft** — `C = (T + L + P)/3` with
percentile normalisation against the corpus (`qT = 0.0375`, `qL = 0.0288`). That is the
corpus-relative design the project rejected, and the abstract now claims the opposite in print
("corpus-independent"). Nothing in the file says it is obsolete, and it cites `/tmp/rev.py`, a
path that no longer exists. A reviewer opening it first will believe the index is
corpus-relative — precisely the criticism the current design exists to answer.

Move to `reports/history/` as `COEFFICIENT_REPORT_superseded.md`, with a header line saying
what replaced it and when.

### B4. Stale figures in the method write-up

`reports/PIPELINE_OVERVIEW.md` predates the zero-film change and the GeoNames re-typing: CMU
**0.261** (now 0.256) and **42,207** CMU summaries (42,306 — your draft had it right, mine did
not). Rewrite as `docs/METHOD.md`, with the abstract's terminology and Table 1 figures.

## C. Cruft — **needs your permission to delete**

Nothing below is referenced by any code path.

`__pycache__/` ×3 · `.ipynb_checkpoints/` ×3 (including a stale copy of `paths.py` under
`src/` and a superseded `cmu_cleaning_pipeline-checkpoint.ipynb`) · `02_clean_cmu.ipynb.bak` ·
`coefficient.py.bak` · `cmu_cleaning_pipeline_v2.ipynb`, an old notebook sitting inside the
raw-data tree · `desktop.ini` · `.claude/worktrees/` · and two files I left in `.git/`
(`stale-index-lock-claude`, `stale-index-lock-claude2`) when a dry-run `git add` could not
clean up after itself without delete permission.

Keep `gazetteer/gazetteer_review.csv.bak`: `classify_gazetteer.py --restore` needs it.

## D. Structure — **proposed**

### D1. Split `reports/` by audience

Five Markdown files sit together with no indication of status: two current, one superseded, two
addressed to me rather than to a reader.

```
docs/      METHOD.md · DATA_ISSUES.md · abstract_dh2027.md
reports/   validation_sample.csv
           history/  CODE_AUDIT.md · CHANGES.md · COEFFICIENT_REPORT_superseded.md · REORG_PLAN.md
```

`history/` gets a one-line README saying these record how the project got here and are not
current documentation.

### D2. `FIXES_TODO.md` is misfiled and misnamed

Untracked at the repository root, named like a scratch list, it is in fact a register of seven
real defects in the Italian data — 18 films with mis-reconciled Wikidata IDs that carry the
**wrong Wikipedia plot**, 59 rows with misaligned coordinate arrays, wrong-continent
geocodings, and the open question of Filmitalia's operational definition of "Italian film".

A reviewer should see it: it is evidence of diligence, and two items bear on the validity of
the Italian results the abstract reports. Move to `dh-2027/docs/DATA_ISSUES.md`, tracked and
linked from the README.

It also records that `filmitalia_geocoded.csv` has **3,762** rows against the **3,751** the
abstract cites. The abstract's figure is the one the code produces, so it is right — but the
discrepancy should be explained in a line of `DATA_ISSUES.md` rather than left for a reviewer
to find.

### D3. Notebook 02 is entered twice

01 → 02 §1–5 → `classify_gazetteer.py` → 02 §6–8 → 03 → 04. Every description has to apologise
for it, and a reviewer running it will suspect a mistake. Splitting into
`02a_extract_cmu.ipynb` and `02b_type_and_assemble.ipynb` makes the order self-evident; the two
halves already communicate only through `nlp.jsonl` and `gazetteer_review.csv`, both on disk,
so the split is mechanical. **Your call** — the one item here with a real cost.

### D4. Notebook outputs leak a local path

Stored outputs in notebooks 02–04 contain
`C:\Users\lucag\...\current-project\...` twelve times. It publishes a home directory and names
a folder that no longer exists, so a reviewer comparing stored output to their own run sees a
mismatch. Keep the outputs — they let a reviewer see what the notebooks print without running
them — and rewrite the prefix to `<project root>`.

### D5. One verification command

`python src/coefficient.py` already reproduces Table 1, but nothing says so until the README.
A `verify.py` running the notebook audit, the path check and the scoring, then diffing against
the published table, would turn "read and hope" into one command that exits non-zero when the
figures move.

## E. Checked, no action

Runs unchanged after the `current-project` → `dh-2027` rename (`paths.py` resolves from its own
location; nothing hard-codes a path). `audit_notebooks.py` clean on all four notebooks.
`coefficient.py` reproduces Table 1 exactly. One implementation of the formula. Schemas
consistent across corpora. `requirements.txt` matches actual imports.

## F. Order

1. Commit the rename with the new `.gitignore`. **(B1, B2)**
2. Delete the cruft once approved. **(C)**
3. Create `docs/`, move the documents, retitle the superseded report. **(D1, D2, B3)**
4. Install the three rewritten READMEs. **(A)**
5. Rewrite `METHOD.md` against the abstract. **(B4)**
6. Rename `C` → `LocIndex` in `coefficient.py` and the CSV header, in one commit. **(A)**
7. Scrub notebook output paths. **(D4)**
8. Decide on D3 and D5.

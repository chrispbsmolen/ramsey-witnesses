# Corrections, credit changes and removals

One entry per change: date, what changed, why, and who asked (with their agreement to be named). Requests go to a
GitHub issue or to chrispbsmolen@gmail.com.

## 13 December 2026

- The history of this repository was rewritten on this date. The rewritten history then replaced the earlier one,
  and the ten tags and the branch `phase2-2026-11-12` point into it. Commit identifiers cited in the repository are
  those of the new history, and where a file records the SHA-256 of a changed file it records the new value. Where
  the repository names a commit for a run, a push or a release, it now names that commit's counterpart in the new
  history, and the dates given are unchanged. Copies made before the replacement hold the earlier history.
- The reason is that earlier versions carried notes about how the work was organized, such as who agreed to, decided
  or ran a step, and marks about text that had been left out. These notes are not part of the table or of its rules.
  They were taken out of every version.
- In all, 37 files, four commit messages and one tag message were changed. `registration/EDITS.md` became
  `registration/README.md`, which keeps the statement of what kind of record the registration pages are. The phase 1
  and 2 registration pages now use American spelling. Amendment 1 of the phase 3 registration, on how long-running
  checks are started, is now a two-sentence summary. The entry of 9 December 2026 on this page about marks in the
  phase 3 registration was taken out with the marks. Among the 37 files are seven programs under `phase3/` and two
  scripts under `phase2/scripts_as_run/`, changed only in comments, docstrings and the text of one note that
  `phase3/make_VI_X.py` writes. They differ in those places from the versions that were run.
- Amendment 2 of `registration/REGISTRATION_phase3.md` said that `clique.c` and `gen0` "already check every classical
  cell". They do not. In `table/cells.csv` the column `best_checks` reads `one checker, every color` for 71 of the 209
  cells and is empty for 30. The words were taken out in the same change.
- No witness, check record, table value or credit was changed, and no rule for obtaining or checking a witness.

## 12 December 2026

- `intake/checks/2026-12-09_kirtchakov_R6_C4_n36/canon.py`, published with the update of 9 December 2026 (tag
  table-2026-12-09), says in its docstring that its function `canonical_hash` was "copied from there unchanged" from
  `intake/check_colormat.py`. The code of the function is the same, line for line, but the copy leaves out that
  function's docstring. The file is part of a check record and is kept as it was. Found by an independent audit.

## 9 December 2026

- `sources/sources.csv` is a closed phase-1 record, pinned by SHA-256 in `table/closed_inputs.csv`. The update of
  7 December 2026 added two rows to it (Van Overberghe's circulant-Ramsey files and the Fidytek and Graff datasets),
  and that of 8 December 2026 changed one of them, without a new pin, so `table/make_register.py` stopped with "closed input changed" from then on. The file
  is restored byte for byte to its pinned form. The phase-3 sources whose files are stored or used are listed in
  `phase3/sources.csv` instead, which `make_readme.py` reads with it for the README's table of sources. That table now also lists William J.
  Wesley's paper and Gweneth McKinley's repository, used for Tables VI to X, and Van Overberghe's row names the
  Wheels and Books folders too.
  `table/check_register.py` now also checks the pins, so the checks run before each push catch such a change. Found
  in the preparation of this update.
- `intake/subgraph/README.md` gave the star K1,41 as an example of a pattern checked by kst.c, though R(C4,K1,41) is
  CITED and no K1,41 color was checked; it now gives K1,40, the largest star checked. In `phase3/README.md`, "one
  deletion from ER_5" now reads "one coloring made by deleting points of ER_5". Both changed in the update of
  8 December 2026 (tag table-2026-12-08b). Found by an independent check.

## 4 December 2026

- Phase-2 files cite Section 6 of Rowley's arXiv:2203.13476v3 (written "Section 6", "Sec. 6" or "Sec.6") for the
  quadrupling route to R(8,8,8), R(8,8,9) and R(9,9,9). The route is in Section 7 of that version, whose introduction
  says that Section 7 deduces the new lower bounds for R3(8) and R3(9). The files are `phase2/NOTES.md`,
  `phase2/coverage.csv`, `phase2/witnesses/manifest.csv`, `phase2/search_records/build_round2__sources.csv`,
  `phase2/checks/logs/build_round2/built/MANIFEST.json`, `phase2/checks/logs/build_round2/logs/builds_quad.jsonl`, the
  scripts as run `phase2/scripts_as_run/build_round2/scripts/build_quad.py` and `rows.py`,
  `phase2/scripts_as_run/mac_batch/wave8/round2/scripts/build_quad.py` and
  `phase2/scripts_as_run/hunt_multicolour/scripts/make_results.py`, and, carried from them, `table/cells.csv` and
  `table/register.csv`. The phase-2 records, logs and scripts are kept as they were, so they still say Section 6.
  Citations of Section 6 of Rowley's Australas. J. Combin. 78(1) paper are about that paper and are not affected.
  Found by the checks of the update of 4 December 2026.

## 22 November 2026

- README.md and phase2/README.md said "One witness above the survey's table was added on 21 November". Phase-2
  witnesses committed earlier also give more than the survey's table: the third-party files for R(3,5,5), R(3,5,6) and
  R(5,5,5,5,5), and R(6,6,6,6,6,6), built here. The sentence now names R(3,3,16), the witness it was about. Found in a review of the
  tables.
- README.md said the files of this repository are MIT except those in `third_party/`. Third-party files in
  `phase2/witnesses/` keep their own licenses (as `phase2/witnesses/manifest.csv` records), and so do the files in
  `intake/witnesses/`. The License section now says where the license or terms of each kind of third-party file are
  recorded. Found in the same review.

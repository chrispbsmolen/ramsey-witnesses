# Corrections, credit changes and removals

One entry per change: date, what changed, why, and who asked (with their agreement to be named). Requests go to a
GitHub issue or to chrispbsmolen@gmail.com.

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
  tables by the maintainer.
- README.md said the files of this repository are MIT except those in `third_party/`. Third-party files in
  `phase2/witnesses/` keep their own licenses (as `phase2/witnesses/manifest.csv` records), and so do the files in
  `intake/witnesses/`. The License section now says where the license or terms of each kind of third-party file are
  recorded. Found in the same review.

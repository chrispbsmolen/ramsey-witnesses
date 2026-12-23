# Corrections, credit changes and removals

One entry per change: date, what changed, why, and who asked (with their agreement to be named). Requests go to a
GitHub issue or to chrispbsmolen@gmail.com.

## 22 December 2026

- Harborth and Krause (HaKr1, Congr. Numer. 161 (2003) 139-150) print the circulant colorings behind R(4,10) >= 92 and
  R(5,8) >= 101, in Table 6 p.145 and Table 8 p.147. Amendment 2 of `registration/REGISTRATION_phase2.md` was "Adopted
  on the condition that no public version of the original authors' coloring exists", and the notes of the two rows in
  `phase2/coverage.csv` say "independent witness found here by search, not the coloring of HaKr1, which is
  unpublished". The paper shows that their colorings were published, and each file found by search is the same graph
  as theirs, so both parts of that label are out of date. Phase 2 had also found a public version without acting on
  it: in its fourth search round, on 13 November 2026, it found (4,10;91) and (5,8;100) graphs on Fujita's page (the
  survey's reference Fuj1, Wayback captures of 16 and 17 January 2014) and recorded them as passing both checkers
  (`phase2/search_records/hunt4__sources.csv`; their SHA-256 values are in `phase2/checks/logs/hunt4/SHA256SUMS`, and
  the files are not in this repository). They are the same graphs, by canonical hash, as the colorings Harborth and
  Krause print. Amendment 2 was not applied to them then. The two colorings were typed in from the paper and checked
  by two checkers, with the records in `intake/checks/2026-12-22_harborth-krause_R4_10_n91/` and
  `intake/checks/2026-12-22_harborth-krause_R5_8_n100/`. Each is the same graph, by canonical hash, as the file found
  here by search. As Amendment 2 says for this case, they are now the primary witnesses for these two numbers,
  credited to Harborth and Krause, and the files found by search stay as second witnesses. `table/make_register.py`
  now puts a witness not found by search before one found here by search at the same order and checks. The sentence of
  the phase-2 section of `README.md` that said "the published coloring is not public" for these cells now says that
  the searches found the witnesses before any public version was found, that Fujita's page held the same graphs, and
  that these colorings were read here on 22 December 2026, in `phase2/README_section.md`, in `phase2/make_phase2.py`,
  which writes it, and so in `README.md`. Left as written, as records of their time: the registration page; the closed
  record `phase2/coverage.csv` and the rows carried from it into `table/register.csv` (the notes of
  `p2:R4_10_n91.g6.gz` and `p2:R5_8_n100.g6.gz`, and the input label quoted in the notes of `p2:R6_15_n400.g6.gz`);
  the status of 4 November, NO_FILE_FOUND, in `results/coverage.csv` and in the column `status_4_nov` of
  `table/cells.csv`; section 5 of `phase2/NOTES.md`, which says these colorings "are not public"; and every other
  phase-1 or phase-2 file that says no copy, no file or no public witness was found for these cells, among them
  `survey/search_notes.csv`, the search records in `phase2/search_records/`, the logs in `phase2/checks/logs/` and the
  scripts as run in `phase2/scripts_as_run/` (`hunt2_multicolour/scripts/make_tables.py`, `build_G3/make_results.py`).
  The paper was read from a copy received by email. Asked by Christopher Smolen.

## 21 December 2026

- Two of the six authors of arXiv:2608.18769 write their names Ljubić and Thürauf. This repository wrote them "Ljubic"
  and "Thuerauf" (the first page of the paper prints the second as Thuerauf). They are now written as the authors
  write them in the credit shown for their certificates (`table/credits_shown.csv`), in the twelve rows of
  `table/intake.csv` that name them, in `table/ai_tools.csv` and in `README.md`, and so in `table/register.csv`,
  `table/cells.csv`, `table/CURRENT.md` and the web page. The closed record `sources/sources.csv`, Amendment 2 of
  `registration/REGISTRATION_intake.md`, the check records and run scripts in `intake/checks/`, and the search records
  and scripts as run in `phase2/` keep the spelling they were written with. Pointed out by one of the authors.

## 19 December 2026

- The credit for the witness files of Nagda, Raghavan and Thakurta (arXiv:2603.09172) read "Nagda, Raghavan and
  Thakurta (AlphaEvolve), arXiv:2603.09172, witness matrices". It now reads "Nagda, Raghavan and Thakurta,
  arXiv:2603.09172, witness matrices". Whether AI tools were used in the work that found a result is now recorded in
  the new column `ai_tools_used` of `table/register.csv`. It says Yes for these files and for those of Cremer, of
  Dauth, of ste-al and of Kirtchakov, as each says in the place that `table/ai_tools.csv` gives, and for the four
  files found here by search. The closed record `sources/sources.csv` keeps its name for the source.
  `table/credits_shown.csv` gives the credit shown, and one intake row of `table/intake.csv` that quoted the credit
  now points to that file. Asked by Christopher Smolen.

## 14 December 2026

- In `phase3/coverage.csv`, the 20 rows of Table Va with G = P_s and H = C_r, r even and s <= r, take their
  construction from Faudree, Lawrence, Parsons and Schelp, Discrete Math. 10 (1974), p.274, Theorem 3, and quote it
  as "The graph K_{r-1} u K_{[s/2]-1} shows R(C_r, P_s) > r + [s/2] - 2". The page prints the last bracket as
  [½s], so the quotation should end "r + [½s] - 2". The value and the graph are the same. The same words
  stand in `phase3/make_phase3.py`, which wrote the file. The file and the program are left as they were. Found when
  each quotation in the five `phase3/coverage*.csv` files was compared by program with a typed copy of the cited page.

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
- `README.md` said, in step 1 of "How to use this", that `table/cells.csv` has one row for each lower bound in the
  survey. `table/cells.csv` has 209 rows, and by the transcription `phase3/cells_DS1rev18_tables_III_XIII.csv` the
  survey's Tables IIIa to X, XII and XIII have 703 entries with a lower side. The sentence now says that
  `table/cells.csv` has one row for each number it covers, and step 1 goes on to say that each of those 703 entries
  has a row in the five `phase3/coverage*.csv` files. Found in a check of the README on this date.

The entries that follow under this date come from an audit of the repository's statements, made on 11 December 2026,
and from the checks of these entries. These entries leave records, logs, registrations and commit messages as they
were, and correct pages that describe the repository.

- Rows of `table/register.csv` and `table/cells.csv` cite Xu, Xie, Exoo and Radziszowski, Electron. J. Combin. 11
  (2004) #R35, with wrong page numbers. "Cor. 5 p.15", also written "Cor. 5, p.15", stands in the rows for R(9,9,9),
  R(8,8,9) and R(3,5,7). Corollary 5 is on page 16. "Thm 7 pp.10-11" stands in the rows for R(9,9,9) and R(3,4,8). Theorem 7 is on page 11
  and its proof ends on page 12. "Cor. 3 p.11" stands in the rows for R(9,9,9), R(3,5,7), R(3,3,3,10) and R(3,3,3,11).
  Corollary 3 is on page 12. "Thm 1 [Giraud] p.5 and Cor. 1 p.5" stands in the row of `table/register.csv` for the
  witness `p2:R4x4_n633.lengths.gz` and in the R(4,4,4,4) row of `table/cells.csv`. Theorem 1 and Corollary 1 are on
  page 6. These rows are carried from `phase2/coverage.csv`. Wrong page numbers from this list also stand in other
  files under `phase2/` and in a copy of one phase 2 script under
  `intake/checks/2026-11-29_built_R3_3_3_7_n258/build/`.
- The message of commit 06fcde3 (4 December 2026) says that Fred Rowley's coloring for R(3,10,10) was checked by
  "clique.c --sym and gen0 on the vertex-0 neighborhoods". The check record
  `intake/checks/2026-11-28_rowley_R3_10_10_n2480/checks.jsonl` shows `clique --sym` run on each whole color graph
  (2,480 vertices) and gen0 run on the vertex-0 neighborhoods.
- `registration/REGISTRATION_intake.md` lists the notices that CC BY 4.0, section 3(a), requires, and the list is
  incomplete. It leaves out item 3(a)(1)(C), which requires one to "indicate the Licensed Material is licensed under this
  Public License" and to include the license text or a link to it. It gives item 3(a)(1)(B) as a note if the file
  was modified, without that item's second half, on keeping an indication of earlier modifications
  (creativecommons.org/licenses/by/4.0/legalcode.en, read 13 December 2026).
- `registration/REGISTRATION_intake.md` says that the logs and the scripts as run are stored under
  `intake/checks/<id>/`. The folder `intake/checks/2026-11-28_built_R8_8_8_n6533/` holds the scripts of the build
  (`build/build888.py`, `build/aut.py`, `build/nb.py`) and `build/build.jsonl`. Its `CHECKS.md` quotes the output
  lines of the checks of colors 0 and 1, and the outputs themselves are not stored. The row's decision is pending
  and stays pending.
- `phase3/coverage.csv` and `phase3/COVERAGE.md`, row Vb C4 K9, cite "Radziszowski and Tse, JCMCC 42 (2002), p.9".
  Page 9 is a page of the authors' copy of the paper. In the journal the paper is on pages 195 to 207 (the survey's
  reference [RaT]).
- `phase3/VERIFICATION_LOG.md` (6 December) says of the self-test of `intake/subgraph/patterns.py` that "every family
  agrees with networkx's generators", and the message of commit 403428c (7 December 2026) says it "checks each family
  against networkx's generators". The self-test compares each family with a reference graph made in the test. For
  Kk, Ck, Pk, Km,n, Wk, Q3 and Bk the reference is a networkx generator's graph. For Fk, Kk-e, Kk-tP2 and tG it is put
  together from the definition. `intake/subgraph/README.md` said the same as the log and now says what the test does.
  The docstring of `patterns.py` also says the self-test checks every family against vertex and edge counts. It
  asserts those counts for Bk and Fk only.
- `phase3/VERIFICATION_LOG.md` says that of the 144 Table Va rows "140 are the form printed for their case". By the
  rows' own notes the count is 139. Besides R(C4,C5) and R(C4,C6), the row R(C3,P3) carries a note. The proof of
  Theorem 1 of Faudree, Lawrence, Parsons and Schelp (Discrete Math. 10 (1974), p.273) takes the case (3,3) from
  their Proposition 2, and the row uses the graph named in that proof. `README.md` and `phase3/README.md` said "Two"
  and now name the three rows.
- `phase3/VERIFICATION_LOG_VI_X.md` says the strongly regular graphs built here "were each confirmed to have the
  parameters their names say before use", and the docstring of `phase3/graphs_VI_X.py` says `srg_params()` is used
  to confirm this. `phase3/build_VI_X.py` does not compare the parameters with the name. Seventeen rows are built
  from a strongly regular graph whose parameters srg(v,k,l,m) the row names, 13 in Table IXa and 4 in Table IXb. For
  the 13 the build computes the parameters of the graph and of its complement and writes the complement's into the
  row. For the 4 it computes none. Computed for this entry from the 17 stored witness files, each graph has the
  parameters its row names. Some other rows are built from strongly regular graphs and name no parameters. One is
  R(W4,W4) in Table VIII, built from the Paley graph of order 17, whose witness file is byte for byte that of the
  Table IXa row R(B4,B4).
- `README.md` said that each witness entered since 21 November 2026 has its check record in `intake/checks/<id>/`.
  The record of R(3,3,16), entered on 21 November 2026, is in `phase2/CHECKS.md`. The sentence now points to the
  `check_record` column and names the exception.
- `intake/witnesses/NOTICE.md` opened with "Each file here is a third-party file", though its next paragraph names
  two files built here. The sentence now says so.
- `phase3/README.md` said that the checkers for a complete forbidden graph are `clique.c` and `gen0.c`, "as for the
  classical cells". Not every classical cell is checked by two checkers (see the item above on Amendment 2). The
  quoted words are removed. The same words remain in the docstring of `intake/subgraph/check_subgraph_colormat.py`,
  a program, which is left as it was.
- `README.md` and `phase3/README_section.md` put "(CC BY 4.0)" after the names of Lin and Peng, Zhao and Wei and
  William J. Wesley. Of the three, `phase3/sources.csv` has a row only for Wesley's paper, with that license. The
  words are removed from the sentence. The README's table of sources has a column `license found`, filled for each
  source it lists.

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

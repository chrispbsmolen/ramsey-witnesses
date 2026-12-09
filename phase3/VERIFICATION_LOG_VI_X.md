# Phase 3 verification log, Tables VI, VII, VIII, IXa, IXb and X

Times are Chicago time. "Cloud" is a Linux workspace with 2 cores. "Mac" is Christopher Smolen's computer (Apple M4 Max), where
a job runs only when he starts it.

## The book and SAT checks (registration, Amendment 4)

- **8 Dec, cloud.** networkx's VF2 did not finish on the larger patterns of these tables. B10 in the Paley graph of
  order 41 had no answer after 100 s, while `subg.c` answered in 7 s. W10 in a 27-vertex coloring had no answer after
  200 s, while `subg.c` took 5.8 s and a SAT encoding 0.08 s and 11.5 s on its two colors. The SAT encoding had no answer
  after 300 s for B10 in the Paley graph of order 41. Christopher Smolen approved Amendment 4 at 16:09. `book.c` (C),
  `book_count.py` (Python) and `sat_sub.py` (SAT, CaDiCaL 1.5.3 through python-sat 1.9.dev26) were written, with
  `test_book.py` and `test_sat.py`. On every graph up to 7 vertices both tests gave 0 disagreements with the brute-force
  count before any witness was checked in the cloud. Amendment 4 asks for the tests up to 8 vertices before any witness
  is checked; those ran on the Mac at 21:56, in the same run as the published checks and before them, so the cloud
  checks below were trial checks and none of their records is published.
- **8 Dec, cloud.** The survey's Table VIII has a row W3, and its W3 is K3. `patterns.py` did not accept W3. It now reads
  W3 as K3, and its self-test includes the identity W3 = K3. As the note to Amendment 4 says, a complete graph under any
  name is checked by `clique.c` and `gen0`.
- **8 Dec 21:56 to 22:10, Mac, 12 cores, the full checker test** (`intake/subgraph/run_mac.sh 12`, output in
  `checker_tests_VI_X/`). 1 to 7 vertices 117,688 pairs and 8 vertices 1,160,524 pairs, 0 disagreements among `subg.c`,
  VF2 and brute force. Known values PASS. `test_kme.py` 67,990 pairs and `test_kst.py` 176,774 pairs, 0 disagreements.
  `test_book.py`, B2 to B6 on every graph on 1 to 8 vertices, gave 67,990 pairs, 24,855 with a copy, and 0 disagreements.
  `test_sat.py`, 94 patterns on every graph on 1 to 8 vertices, gave 1,278,212 pairs, 736,512 with a copy, and 0
  disagreements. No compiler warnings.

## The witnesses

- **8 Dec, cloud.** `phase3/build_VI_X.py` and `phase3/graphs_VI_X.py` were written from the survey's step-0 inventory of
  these tables. The strongly regular graphs built here (Paley graphs, Kneser graphs, the rook graph K4 x K4, the Latin
  square graph L3(6), the lines of PG(3,2), the Schlafli graph and the polar graphs over GF(2)) were each confirmed to
  have the parameters their names say before use. Wesley's 2-block circulants and matrices are read from the text of his
  paper. Van Overberghe's and McKinley's graphs come from their repositories at fixed commits. A graph from a file is
  given the color in which it avoids the row's graph, and the build stops unless exactly one color works (both work
  when the two graphs are the same).
- **8 Dec, cloud, the searches.** These cover the 26 cells for which no published construction or file was available
  here (Christopher Smolen, 15:56), and VII B10/C4 and IXa B4/B9, whose cited constructions were not read here (his
  answer of the same evening). All 28 were found. Four are circulant colorings found by exhaustive search; 24 were found
  by a SAT search, three of them only among block-circulant colorings. What was tried, in order, is in
  `search_VI_X/ATTEMPTS.md`. The time-limit argument of the first SAT runs had no effect, because CaDiCaL in python-sat
  cannot be interrupted. It was removed, and every coloring was made again with the program as published
  (`search_VI_X/run_searches.sh`); the colorings came out the same.
- **8 Dec, cloud.** Every witness was built and checked; all 204 passed. The eight IXb cells that need strongly regular
  graphs on 45 to 280 vertices not built here stay CITED, as Christopher Smolen decided that evening.
- **8 Dec 22:10:46 to 22:13:39, Mac, 12 parts, the published check records** (`phase3/run_VI_X_mac.sh 12`, after the
  checker test of 21:56 in the same run). The three arXiv papers were fetched and the two repositories cloned in the
  run, and each file matched its SHA-256 in `build_VI_X.py`. 204 witnesses, all PASS. There were 408 no-copy checks,
  168 by `book.c` and `book_count.py`, 183 by `subg.c` and `sat_sub.py`, and 57 by `clique.c` and `gen0`. There were 408
  planted copies found and 408 one-vertex-larger controls found, one of each in every color of every witness.
  `make_VI_X.py`, run in the cloud on the same files fetched there (each matching its SHA-256), rebuilt every witness byte
  for byte from `build_VI_X.py`.
- **8 Dec, after the published run.** `build_VI_X.py` changed in its output text only. Its construction and source
  strings were reworded, and one line in `row()` now removes bracketed survey references from the source strings
  (they are in survey_ref); item 3.3.1(c) is named in full, and the docstring was made exact (part file names,
  --no-check, pages). In `graphs_VI_X.py` a docstring now gives p.7 of Wesley's paper, where the 2-block Cayley graph
  is defined, for p.6, and the function for Zhao and Wei's construction is named `zhao_wei_f` (it was misnamed
  `zhao_wang_f`; `build_VI_X.py` calls it by the new name). No graph, route or check changed, so these two files differ from the SHA-256 in the run's log
  only by these edits. In `make_VI_X.py` the notes of the eight CITED rows now give only the parameters the survey
  prints, and every abbreviation is expanded from the transcription's notes, so the letter L of Table VIII reads LidP
  and LidMPV as the table's caption says. `make_VI_X.py` was run again on the same build and rebuilt every witness byte
  for byte. `search_VI_X/run_searches.sh` was changed to write its command lines without a trailing space, and the
  searches were run again; the 19 logs of the SAT searches without options changed in that line only, and every
  coloring came out the same.

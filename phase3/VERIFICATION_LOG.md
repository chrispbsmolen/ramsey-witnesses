# Phase 3 verification log (Tables Va and Vb)

Times are Chicago time. "Cloud" is a Linux workspace with 2 cores. "Mac" is Christopher Smolen's computer (Apple M4 Max), where
a job runs only when he starts it.

## The checkers

- **5 Dec to 6 Dec, cloud: geng.** Built from the nauty 2.8.8 source in the pynauty 2.8.8.1 source package
  (SHA-256 454d3b0e605d649d13478afb090daef4a152f15c4a337a391fe69fded7e683f2). It counts 1, 2, 4, 11, 34, 156, 1044 and 12346
  graphs on 1 to 8 vertices (OEIS A000088).
- **6 Dec, cloud: pattern self-test.** `intake/subgraph/patterns.py`: every family agrees with networkx's generators and the
  survey's identities. PASS.
- **6 Dec, cloud: test against brute force, 1 to 7 vertices.** 117,688 graph and pattern pairs, 0 disagreements among `subg.c`,
  VF2 and the brute-force count.
- **6 Dec, cloud: negative control.** A copy of `subg.c` with one comparison changed (`<` to `<=` in the degree test) was run
  through the same test on 1 to 5 vertices. The test caught it with 632 disagreements and exited with an error.
- **6 Dec, cloud: known values.** R(K3,K3) = 6, R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9, each re-derived
  exhaustively by both checkers: PASS.
- **6 Dec 12:42 to 12:48, Mac, 12 cores: first sources (`subg.c` SHA-256 fd1321a1...).** 1 to 7 vertices: 117,688 pairs, 0
  disagreements. 8 vertices: 12,346 graphs x 94 patterns in 12 chunks covering every graph, 0 disagreements. Known values PASS.
  The compiler warned that a variable in the graph6 reader might be used uninitialized after the error exit. The error
  function exits, so no result could be affected. The cause was fixed by declaring the error function as one that does not
  return. The fixed `subg.c` passed the 1 to 7 vertex test in the cloud.
- **6 Dec 18:23 to 18:30, Mac, 12 cores: `subg.c` SHA-256 d81d1733...** No compiler warnings. 1 to 7 vertices: 117,688
  pairs, 0 disagreements. 8 vertices: 12,346 graphs x 94 patterns in 12 chunks covering every graph, 1,160,524 pairs, 0
  disagreements. Known values PASS.
- **6 Dec 20:56 to 21:02, Mac, 12 cores: final sources.** A review found that a comment in `patterns.py` gave the survey's
  page for the graph definitions as p.4; they are on p.5. The comment was corrected (`patterns.py` SHA-256 7cbd4833...)
  and the whole test was run again on the final sources: no compiler warnings, 1 to 7 vertices 117,688 pairs and 8
  vertices 1,160,524 pairs over all 12,346 graphs, 0 disagreements, known values PASS.
- **7 Dec 03:01 to 03:07, Mac, 12 cores: the same sources, with the corrected test script.** A fresh review found that
  `run_mac.sh` waited with a bare `wait`, which on newer versions of bash also waits for the process that copies its
  output to `run.log`, and so never returns there; it also ignored a failing test process. It now waits for its own test
  processes only and stops with an error if any fails. The whole test was run again: no compiler warnings, 1 to 7
  vertices 117,688 pairs and 8 vertices 1,160,524 pairs over all 12,346 graphs, 0 disagreements, known values PASS. The
  output is in `phase3/checker_tests/`.

## The witnesses

The witnesses were first built and checked on 6 Dec in the cloud, from 16:07 (Table Va, Table Vb and the C4 cells from
authors' graphs, all PASS). Those checks used `subg.c` d81d1733..., which at that time had passed the 1 to 7 vertex test
but not yet the 8 vertex test that the registration requires before any witness is checked (the earlier version, which
passed the full test at 12:42, differs only in the declaration that fixed the compiler warning). On 6 Dec 18:47
R(C6,C9) was rebuilt: a review of every Table Va row against its paper's case analysis found it built in a form that is
printed, but for another range (K5 u K5, Faudree and Schelp, Corollary 4, the form for 2r <= 2m + 1 <= 3r - 1), while for
2m + 1 = 9 = 3r the corollary prints K_{2m} u K_{r-1}, that is K8 u K2.

So that every published record comes from fully tested checkers, all witnesses were checked again after the 20:56 test:

- **6 Dec 21:48 to 21:53, Mac, 12 parts: every witness, with the final sources.** `phase3/recheck_mac.sh` rebuilt the 144
  Table Va colorings and the 37 from Chvátal and Harary's lemma, rebuilt the K11 and K12 colorings from House of Graphs
  44167, and checked these and the K7, K8 and K10 colorings. Each color was checked by `subg.c` and VF2 (a path or cycle)
  or by `clique.c` and `gen0` (a forbidden graph named K_m), with a planted copy where the pattern fits (in 16 colors of the P3 rows
  of Table Va the pattern has more vertices than the coloring, so it cannot be planted and cannot occur) and
  one-vertex-larger controls (432 for Table Va, 84 for Table Vb). 186 check records, all PASS. All 181 rebuilt
  colorings are byte for byte the stored witnesses. Every record lists the SHA-256 of the checker sources it ran
  (`subg.c` d81d1733..., `patterns.py` 7cbd4833..., the same files tested at 20:56). The slowest single check was VF2
  looking for C9 in the bipartite color of R(C9,P10), at 234 s.
- **6 Dec 22:20 and 23:19, after the re-check: the K7, K8 and K10 files are not stored.** None of their sources gives
  a license that allows it (the author copy of Radziszowski and Tse states none; arXiv holds 1310.3017 under its
  non-exclusive license to distribute), so under rule 4 of the registration each is listed with its address and
  SHA-256 like the K11 and K12 colorings. `recheck_mac.sh` now rebuilds K7 and K8 from the author copy (SHA-256
  205baf02...) and K10 from the arXiv e-print (SHA-256 9805f4dc...) and compares their SHA-256. The same edit makes the script compare House of Graphs 44167 by its adjacency
  list, since the API reply also carries a view counter. The checks are unchanged: the colorings checked at 21:48 are the
  same files (K7 776e6bd0..., K8 a11c08f0..., K10 80370742...).
- **7 Dec, after a fresh review of the first gated push.** The review found three things in the checking itself. (1) C3 is
  the complete graph K3, but the wrapper chose the clique checkers by the name K_m only, so the 18 colors whose forbidden
  graph is C3 went to `subg.c` and VF2, against Amendment 2. The wrapper now takes a pattern as complete when it has every
  edge. (2) `subg.c` and VF2 read a copy of the witness rewritten by the wrapper, not the witness file. They now read the
  witness file itself. (3) The published `recheck_mac.sh` was a later edit of the script that made the 21:48 records.
  The script now writes its output in the form `phase3/make_phase3.py` reads, so the published records are its output.
- **7 Dec 03:07 to 03:12, Mac, 12 parts: every witness again, after the checker test of 03:01.** `phase3/recheck_mac.sh 12`
  as published here. 186 check records, all PASS: 356 planted copies found, 16 not plantable as before, 516
  one-vertex-larger controls (432 for Table Va, 84 for Table Vb). The 18 C3 colors and the 42 K_m colors were checked by
  `clique.c` and `gen0`, the other 312 colors by `subg.c` and VF2. All 181 rebuilt colorings are byte for byte the
  stored witnesses, and the five that are not stored have the SHA-256 in `coverage.csv`. Every record lists the SHA-256 of
  the wrapper and the checker sources it ran (`check_subgraph_colormat.py` c9be79d6..., `subg.c` d81d1733...,
  `patterns.py` 7cbd4833...). The slowest single check was VF2 looking for C9 in R(C9,C10)'s coloring on 18 vertices, at
  227 s. The check records published in `intake/checks/` are the ones from this run; they replace those of 21:48. Their
  folder names carry the date of this release, 6 December; the `logged_at` time in each record says when it ran.
  After this run, files changed only in parts the builds and checks do not read: the wording of the READMEs, this
  log, the registration and its EDITS.md, the docstring of `phase3/build_Vb.py`, and the wording of the
  `survey_ref_from` column, which `phase3/make_cells_V.py` writes into `phase3/cells_V.csv` and `phase3/coverage.csv`
  (no other column changed).
- Of the 144 Table Va rows, 140 are the form printed for their case, R(C4,C5) and R(C4,C6) use a printed sentence just
  outside the range the paper states for it (their notes say so), and R(C3,C3) and R(C4,C4) are the 5-cycle coloring.

Each witness's full record is in `intake/checks/2026-12-06_phase3_<id>/checks.jsonl`.

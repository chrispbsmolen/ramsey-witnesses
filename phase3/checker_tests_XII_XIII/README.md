# Checker tests before the Table XII and XIII checks

This is the output of `intake/subgraph/run_mac.sh 12`, run on 12 December 2026 from 14:33:43 to 14:50:58 CST on a Mac,
with the 8-vertex tests split into 12 parallel parts, as the first step of `phase3/run_XII_XIII_mac.sh`. The witness
checks of Tables XII and XIII ran after it, in the same run. The SHA-256 sums of the inputs are the first lines of
`out_20261212_143343/run.log` (`subg.c` d81d1733..., `patterns.py` e26874e9..., `sat_sub.py` f8ba73e5..., `bipartite.c`
48ec5be0..., `bipartite.py` 3b04dd19..., `test_bipartite.py` 681c0a82..., `check_subgraph_colormat.py` 22bb31a9...). Python 3.12.10, numpy 2.5.3,
networkx 3.7, python-sat 1.9.dev26.

Results, from `run.log` and the chunk logs.

- Every graph on 1 to 7 vertices against 94 patterns, 117,688 pairs, and every graph on 8 vertices against the same
  patterns in 12 chunks, 1,160,524 pairs. There were 0 disagreements among `subg.c`, VF2 and the brute-force count, and the
  chunks cover all 12,346 graphs.
- Known values re-derived by both checkers (KNOWN VALUES PASS).
- `test_kme.py` 67,990 pairs, `test_kst.py` 176,774 pairs (80,426 with a copy), `test_book.py` 67,990 pairs (24,855 with
  a copy) and `test_sat.py` 1,278,212 pairs (736,512 with a copy), each with 0 disagreements.
- New for these tables (registration, Amendment 5). `test_bipartite.py`. For every graph on 1 to 8 vertices, 13,598
  graphs, the answers of `bipartite.c` and `bipartite.py` were compared with a brute-force reference (a graph on at most
  8 vertices is bipartite exactly when it has no copy of C3, C5 or C7). There were 0 failures. The numbers of bipartite
  graphs on 1 to 8 vertices were 1, 2, 3, 7, 13, 35, 88 and 303.
- The build gave no compiler warnings.

`SHA256SUMS.txt` lists every file the run wrote. The ten graph lists in `known/` (`h5.g6` to `h9.g6` and `c5.g6` to `c9.g6`)
are left out of the repository, as in `phase3/checker_tests/`. `run_mac.sh` makes them again, and their sums are in
`SHA256SUMS.txt`.

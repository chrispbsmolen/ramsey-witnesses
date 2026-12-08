# Checker tests before the Table IIIa and IIIb checks

This is the output of `intake/subgraph/run_mac.sh 12`, run on 7 December 2026 from 18:17:34 to 18:24:34 CST on a Mac with
12 cores, as the first step of `phase3/run_III_mac.sh`. The witness checks of Tables IIIa and IIIb ran after it, in the
same run, with the same sources. Their SHA-256 sums are the first lines of `out_20261207_181733/run.log`
(`check_subgraph_colormat.py` 8cc0fed2..., `subg.c` d81d1733..., `patterns.py` 7cbd4833..., `clique.c` 137a1002...,
`gen0.c` d82e1855...).

Results, from `run.log`.

- Every graph on 1 to 7 vertices against 94 patterns, 117,688 pairs, and every graph on 8 vertices against the same
  patterns in 12 chunks, 1,160,524 pairs. There were 0 disagreements among `subg.c`, VF2 and the brute-force count, and the
  chunks cover all 12,346 graphs.
- R(K3,K3) = 6, R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9 re-derived by both checkers.
- New for these tables, `test_kme.py`. For every graph on 1 to 8 vertices and K_k - e with k = 4 to 8, the check of
  `check_subgraph_colormat.py` by `clique.c` and by `gen0` was compared with the brute-force count. There were 67,990 graph
  and pattern pairs, 16,030 of them with a copy, and 0 disagreements.
- The build gave no compiler warnings.

`SHA256SUMS.txt` lists every file the run wrote. The ten graph lists in `known/` (`h5.g6` to `h9.g6` and `c5.g6` to `c9.g6`)
are left out of the repository, as in `phase3/checker_tests/`. `run_mac.sh` makes them again, and their sums are in
`SHA256SUMS.txt`.

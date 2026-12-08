# Checker tests before the Table IVa, IVb and IVc checks

This is the output of `intake/subgraph/run_mac.sh 12`, run on 8 December 2026 from 14:11:52 to 14:23:06 CST on a Mac with
12 cores, as the first step of `phase3/run_IV_mac.sh`. The witness checks of Tables IVa, IVb and IVc ran after it, in the
same run, with the same sources. Two earlier runs that day (04:45 and 10:20) passed as well; why they were repeated is in
`VERIFICATION_LOG_IV.md`. The SHA-256 sums of the inputs are the first lines of `out_20261208_141152/run.log`
(`check_subgraph_colormat.py` d4dec824..., `subg.c` d81d1733..., `patterns.py` 7cbd4833..., `kst.c` 74412a84...,
`kst_count.py` 350eac16..., `test_kst.py` ed9dc8e1...).

Results, from `run.log` and the chunk logs.

- Every graph on 1 to 7 vertices against 94 patterns, 117,688 pairs, and every graph on 8 vertices against the same
  patterns in 12 chunks, 1,160,524 pairs. There were 0 disagreements among `subg.c`, VF2 and the brute-force count, and the
  chunks cover all 12,346 graphs.
- R(K3,K3) = 6, R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9 re-derived by both checkers.
- `test_kme.py` (K_k - e by `clique.c` and `gen0`, k = 4 to 8): 67,990 graph and pattern pairs, 0 disagreements.
- New for these tables, `test_kst.py` (registration, Amendment 3). For every graph on 1 to 8 vertices and K1,t (t = 2 to 7),
  K2,t (t = 3 to 6) and K3,t (t = 3 to 5), the answers of `kst.c` and `kst_count.py` were compared with the brute-force
  count. There were 176,774 graph and pattern pairs, 80,426 of them with a copy, and 0 disagreements. K2,2 = C4 is not in
  this list because it stays with `subg.c` and VF2, which the tests above cover.
- The build gave no compiler warnings.

`SHA256SUMS.txt` lists every file the run wrote. The ten graph lists in `known/` (`h5.g6` to `h9.g6` and `c5.g6` to `c9.g6`)
are left out of the repository, as in `phase3/checker_tests/`. `run_mac.sh` makes them again, and their sums are in
`SHA256SUMS.txt`.

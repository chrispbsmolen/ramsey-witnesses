# Checker tests before the Table VI to X checks

This is the output of `intake/subgraph/run_mac.sh 12`, run on 8 December 2026 from 21:56:55 to 22:10:46 CST on a Mac with
12 cores, as the first step of `phase3/run_VI_X_mac.sh`. The witness checks of Tables VI, VII, VIII, IXa, IXb and X ran
after it, in the same run, with the same sources. The SHA-256 sums of the inputs are the first lines of
`out_20261208_215655/run.log` (`check_subgraph_colormat.py` e5a3f45d..., `subg.c` d81d1733..., `patterns.py`
e26874e9..., `book.c` 2c530e99..., `book_count.py` d2456fcb..., `sat_sub.py` f8ba73e5..., `test_book.py` 96a7c666...,
`test_sat.py` fa827e05...). Python 3.12.10, numpy 2.5.3, networkx 3.7, python-sat 1.9.dev26.

Results, from `run.log` and the chunk logs.

- Every graph on 1 to 7 vertices against 94 patterns, 117,688 pairs, and every graph on 8 vertices against the same
  patterns in 12 chunks, 1,160,524 pairs. There were 0 disagreements among `subg.c`, VF2 and the brute-force count, and the
  chunks cover all 12,346 graphs.
- R(K3,K3) = 6, R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9 re-derived by both checkers.
- `test_kme.py` gave 67,990 graph and pattern pairs and 0 disagreements, and `test_kst.py` 176,774 pairs, 80,426 with a
  copy, and 0 disagreements.
- New for these tables (registration, Amendment 4).
  - `test_book.py`. For every graph on 1 to 8 vertices and B2 to B6, the answers of `book.c` and `book_count.py` were
    compared with the brute-force count. There were 67,990 graph and pattern pairs, 24,855 of them with a copy, and 0
    disagreements.
  - `test_sat.py`. For every graph on 1 to 8 vertices and the 94 patterns of `test_small.py`, the answer of `sat_sub.py`
    was compared with the brute-force count, and every map it reported was checked against the host's edges. There were
    1,278,212 graph and pattern pairs, 736,512 of them with a copy, and 0 disagreements.
- The build gave no compiler warnings.

`SHA256SUMS.txt` lists every file the run wrote. The ten graph lists in `known/` (`h5.g6` to `h9.g6` and `c5.g6` to `c9.g6`)
are left out of the repository, as in `phase3/checker_tests/`. `run_mac.sh` makes them again, and their sums are in
`SHA256SUMS.txt`.

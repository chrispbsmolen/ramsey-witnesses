# Checker tests on the final sources

This is the output of `intake/subgraph/run_mac.sh 12`, run on 7 December 2026 from 03:01:49 to 03:07:54 CST on a Mac with
12 cores, Python 3.12.10, numpy 2.5.3 and networkx 3.7. The sources tested are the ones in `intake/subgraph/`; their SHA-256
sums are the first lines of `out_20261207_030149/run.log` (`subg.c` is d81d1733..., `patterns.py` 7cbd4833...).

Results, from `run.log`:

- Every graph on 1 to 7 vertices against 94 patterns: 117,688 pairs, 0 disagreements among `subg.c`, VF2 and the brute-force
  count.
- Every graph on 8 vertices (12,346) against the same 94 patterns, in 12 chunks: 1,160,524 pairs, 0 disagreements. The merge
  confirmed that the chunks cover all 12,346 graphs.
- R(K3,K3) = 6, R(C4,C4) = 6, R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9 re-derived by both checkers.
- The build gave no compiler warnings.

`SHA256SUMS.txt` lists every file the run wrote. The ten graph lists in `known/` (`h5.g6` to `h9.g6` and `c5.g6` to `c9.g6`,
4,581,892 bytes together) are left out of the repository. `h5.g6` to `h9.g6` are the output of `geng` on 5 to 9 vertices
and `c5.g6` to `c9.g6` their complements, written by `test_known.py`; `run_mac.sh` makes them again (with the pynauty
2.8.8.1 source package from PyPI beside it, see `intake/subgraph/README.md`), and their sums are in `SHA256SUMS.txt`. Every other file is here and matches its sum.

# Computer searches for Tables IVa, IVb and IVc

Christopher Smolen decided on 7 December 2026 that the Table IV entries for which no published construction or
file was available here are searched for by computer. Each witness found this way is credited
"found here by computer search"; the bound itself stays credited to the survey's reference. Every witness is then
checked like all others by intake/subgraph/check_subgraph_colormat.py; a search program is never the check.

Programs (C, compiled with `cc -O2`, `-lm` for sa.c; `er_delete.py` is Python):

- `circ.c`: every circulant coloring of K_N (color 0 joins i and j when j - i is in +-D), exhaustively.
- `bc.c`: every 2-block circulant coloring of K_N, N = 2b, exhaustively (sets D00, D11, D01).
- `bc1.c`: the same with one more vertex joined in color 0 to all of block 0, block 1, both or neither.
- `sa.c`: simulated annealing over all colorings of K_N; the cost is the sum, over the two colors and the s-sets
  of each, of the number of common neighbors beyond t - 1.
- `er_delete.py`: the deletion sets of the polarity graph ER_q that keep a given min degree, exhaustively.

Witnesses from circ.c, bc.c, bc1.c and er_delete.py are written as their parameters in phase3/build_IV.py, which
rebuilds them. Witnesses from sa.c are stored in `found/` (one row of digits per vertex, the digit is the color of
edge ij). They were found on Linux x86_64 (gcc -O2) on 7 December 2026 with these commands, and
four of them were rerun on that machine with the same output byte for byte; sa.c uses the C library's exp(), so another
system may follow a different path:

| witness | command (N, s0, t0, s1, t1, seed, iterations) |
|---|---|
| IVa_C4_K1x12_n16 | `sa 16 2 2 1 12 1 60000000` |
| IVa_C4_K1x22_n27 | `sa 27 2 2 1 22 1 60000000` |
| IVa_C4_K1x24_n29 | `sa 29 2 2 1 24 1 60000000` |
| IVa_C4_K1x27_n32 | `sa 32 2 2 1 27 1 60000000` |
| IVa_C4_K1x8_n11 | `sa 11 2 2 1 8 1 60000000` |
| IVb_K2x5_K1x6_n13 | `sa 13 2 5 1 6 1 30000000` |
| IVb_K2x6_K2x2_n11 | `sa 11 2 6 2 2 1 30000000` |
| IVb_K3x3_K2x4_n15 | `sa 15 3 3 2 4 1 30000000` |
| IVb_K3x4_K1x6_n13 | `sa 13 3 4 1 6 1 30000000` |
| IVb_K3x4_K2x3_n13 | `sa 13 3 4 2 3 1 30000000` |
| IVb_K3x5_K1x4_n12 | `sa 12 3 5 1 4 1 30000000` |
| IVb_K3x5_K1x5_n14 | `sa 14 3 5 1 5 1 30000000` |
| IVb_K3x5_K2x2_n13 | `sa 13 3 5 2 2 1 30000000` |
| IVc_K2x11_K2x2_n17 | `sa 17 2 11 2 2 1 100000000` |
| IVc_K2x6_K2x2_n11 | `sa 11 2 6 2 2 1 30000000` |
| IVc_K2x8_K2x2_n14 | `sa 14 2 8 2 2 1 30000000` |
| IVc_K2x8_K2x3_n17 | `sa 17 2 8 2 3 1 30000000` |
| IVc_K2x8_K2x4_n19 | `sa 19 2 8 2 4 1 30000000` |
| IVc_K2x9_K2x2_n15 | `sa 15 2 9 2 2 1 30000000` |
| IVc_K2x9_K2x3_n18 | `sa 18 2 9 2 3 1 30000000` |
| IVc_K2x9_K2x4_n21 | `sa 21 2 9 2 4 3 30000000` |

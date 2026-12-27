# The run of clique.c on the circulants of Table 7, R(3,39) to R(3,44)

Coniglio, Furini, Ljubic, San Segundo, Thuerauf and Traversi (arXiv:2608.18769) give in their Table 7 a triangle-free
circulant for each of R(3,39) to R(3,44). This folder holds the run that checked them with this repository's
`clique.c` on 12 cores of a Mac, from 15 December 2026, and its answers.

- `lists_39_44.json`: the distance lists of Table 7, read from the PDF's text layer by program.
- `make_graphs.py` writes each whole graph, and `out/triangles.txt` holds `clique.c`'s answer that it has no triangle.
- `make_split.py` splits the search for an independent set into pieces through vertex 0 and says why that is exact.
- `run_r3_39_44.sh` builds the pieces and runs them. `piece.sh` runs one piece.
- `superseded/` holds `piece.sh` as it ran until 18 December 2026 and `run_r3_39_44.sh` as it started the run on 15
  December. On 18 December `piece.sh` was replaced while the run went on, so that a piece stopped by hand is never
  written as an answer, and `run_r3_39_44.sh` was changed to write the new `piece.sh`. The run was not restarted.
  Every answer the old `piece.sh` wrote is NONE or FOUND.
- In both copies of `run_r3_39_44.sh`, the two lines that name folders on the Mac (`D=` and `C=`) give shorter
  paths here, with a comment. Nothing else in any script is changed. A progress script that only counted answers is
  not kept.
- `out/R3_K_vNNN.out`: the answer for each piece, with its seconds. Answers are added here as each graph is accepted.
- By 20 December 2026 (US Central time, the Mac's clock, as for the times in `log.txt` and `out/`) the first start
  had stopped making progress, and the run was started again that day with
  `run_r3_39_44.sh`, which skips finished pieces (`log.txt` has both starts). Twelve programs of the first start, on
  pieces of R(3,44), were still listed on 23 December, at 0% CPU, and were ended by hand that day; `piece.sh` wrote
  `out/R3_44_vNNN.stopped` for each. Every answer here is NONE or FOUND from a piece that ran to its end.
- `pieces_SHA256SUMS`: the SHA-256 of each piece that ran.

`clique.c` was compiled with `cc -O3` from the file with SHA-256
137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same as in this repository. Each graph's check
record is its folder `intake/checks/2026-12-19_coniglio-al_R3_K_nN/`, and for R(3,44)
`intake/checks/2026-12-26_coniglio-al_R3_44_n347/`.

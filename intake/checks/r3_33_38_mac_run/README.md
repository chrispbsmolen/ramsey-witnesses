# The run of clique.c on the circulants of Table 7, R(3,33) to R(3,38)

Coniglio, Furini, Ljubic, San Segundo, Thuerauf and Traversi (arXiv:2608.18769) give in their Table 7 a triangle-free
circulant for each of R(3,33) to R(3,38). This folder holds the run that checked them with this repository's
`clique.c` on 6 cores of a Mac, on 20 December 2026, and its answers. The same six had been checked the same way on
14 and 15 December in a workspace whose outputs were not kept, so they were run again here.

- `lists_33_38.json`: the distance lists of Table 7. They were read from the certificate files at the addresses in
  `table/intake.csv` and compared with the text of Table 7, and they agree.
- `make_graphs.py` writes each whole graph. `graphs_SHA256SUMS` gives the SHA-256 of each graph the run read.
- `run_r3_33_38.sh` runs the check, and `graph.sh` checks one graph. Each whole graph is checked with
  `clique.c --sym`, which looks only for independent sets through vertex 0. That is exact for a circulant, which is
  vertex transitive. `out/triangles.txt` holds the triangle check of each whole graph.
- `out/R3_K_tN.out`: the answer for each graph, with its seconds of elapsed time. Answers are added here as each
  graph is accepted.
- `make_graphs.py` is carried over unchanged from the run for R(3,39) to R(3,44), so its own description names that
  run and says its lists were read from the PDF. Here it only writes the graphs from `lists_33_38.json`.
- In `run_r3_33_38.sh`, the two lines that name folders on the Mac (`D=` and `C=`) give shorter paths here, with a
  comment. Nothing else in any script is changed. `status.sh`, which only showed progress, is not kept.

`clique.c` was compiled with `cc -O3` from the file with SHA-256
137a100275a4a0618412707af2ebee2b1f4fc3b0c24e49bc709b83be09369101, the same as in this repository. Each graph's check
record is its folder `intake/checks/2026-12-20_coniglio-al_R3_K_nN/`.

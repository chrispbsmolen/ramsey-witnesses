# R8_8_8_n6533: what was checked (pending)

Built 28 November 2026 from Fred Rowley's cyclic (3,7,7;673) coloring with triangle-free degree 202
(`intake/witnesses/R3_7_7_n673_rowley.colormat.gz`, sent by him on 28 November 2026), by the route of Rowley,
arXiv:2203.13476v3 Sec. 7: the quadrupling of Xu, Xie, Exoo and Radziszowski, Electron. J. Combin. 11 (2004) #R35,
Cor. 5, applied twice, (3,7,7;673) -> (8,5,7;2692) -> (8,9,8;10768), then the neighborhood of vertex 0 in the K9-free
color. Its size is 9 x 202 + 7 x 673 + 4 = 6533, the order given in the author's email of 28 November 2026.

`build/build888.py` (quad() is the one used for row R(8,8,9)) wrote `build/build.jsonl`: the 10768 coloring is regular in
every color; the neighborhood has 6533 vertices. In the stored file the colors are renumbered 1, 2, 3 -> 0, 1, 2; color 2
is the one that was K9-free in the 10768 coloring. Each color here must have no K8.

Checked here (28 November 2026, cloud; outputs as run):
- `build/aut.py`: 7 generators, each an automorphism of the 10768 coloring; the orbit of vertex 0 is all 10768 vertices.
- Colors 0 and 1 (no K8 in the 10768 coloring, hence none in this one): gen0 on the color neighborhood of vertex 0
  (2091 and 2143 vertices) with K = 7, "NONE n=2091 K=7 start_vertices_done=2091/2091" and
  "NONE n=2143 K=7 start_vertices_done=2143/2143"; clique.c on the same, "NONE 6" both. Controls: K = 6 FOUND, and a
  planted 7-clique FOUND, in both colors (`build/nb.py` writes these inputs).

Not checked by computer: color 2. gen0 with K = 8 on its 6533 vertices (density about 0.58; 4719 of the 6532 edges at vertex 0 have this color) did not finish 5 start
vertices in about 4 minutes. That color has no K8 by the proof of Cor. 5 cited above, whose condition on its input (a
(3,7,7) coloring whose color 0 is triangle-free) is checked in `intake/checks/2026-11-28_rowley_R3_7_7_n673/`.

So the row stays pending under registration/REGISTRATION_intake.md: not every color was checked by both checkers.

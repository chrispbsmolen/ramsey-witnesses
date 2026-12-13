# Phase 3: the survey's other tables (from 6 December 2026)

Phases 1 and 2 covered the classical Ramsey numbers, where every forbidden graph is complete. Radziszowski's
survey (DS1, revision 18) also has Tables IIIa to XIII, its other two-color tables and its cycle tables (Tables XII and
XIII are for three or more colors), with graphs that are not complete, such as
paths, cycles, wheels, books, fans and complete bipartite graphs. A lower bound R(G, H) >= n + 1 is shown by a
coloring of the edges of K_n in two colors, with no copy of G in the first color and no copy of H in the second
(a copy is a subgraph, not necessarily induced). Phase 3 builds and checks these colorings in the order set in
`registration/REGISTRATION_phase3.md`. Each group of tables is published on its own. The first group is Tables Va
(paths and cycles) and Vb (cycles against complete graphs), described from here to the second group's section. The
second group, Tables IIIa and IIIb, the third, Tables IVa, IVb and IVc, the fourth, Tables VI to X, and the fifth,
Tables XII and XIII, have their own sections and files below.

## What is here (first group)

| | |
|---|---|
| `coverage.csv` | One row per cell of Tables Va and Vb with a lower side. Each row gives the survey's value and reference, the label, the witness and its SHA-256, the construction with the sentence it comes from and its page, who gets credit for the file, and the check record. The file has CRLF line endings. |
| `COVERAGE.md` | The same rows in short form, with counts. |
| `witnesses/Va/`, `witnesses/Vb/` | The witness colorings as color matrices: n lines of n digits, where digit c is the color of edge ij. Color 0 must avoid G and color 1 must avoid H. The diagonal is ignored. |
| `../intake/checks/2026-12-06_phase3_<id>/` | One check record per witness: `checks.jsonl`, with every answer of every checker, and `SHA256SUMS`. |
| `build_V.py`, `build_Vb.py` | Build every witness listed in `cells_V.csv` and run the checks. |
| `make_phase3.py` | Writes `coverage.csv`, `COVERAGE.md`, the witness folders and the check records from a build. |
| `scripts/` | Read the authors' graphs used for the five C4 cells K7, K8, K10, K11 and K12 from their published forms (see below). |
| `recheck_mac.sh` | Rebuilds and checks every witness and compares each rebuilt coloring with the stored one (or, for a file not stored, its SHA-256); the published check records are the output of its run of 7 December 03:07 (`VERIFICATION_LOG.md`). |
| `make_cells_V.py` | Writes `cells_V.csv` from the transcription, with the rule for each reference. |
| `cells_V.csv` | The cells of Tables Va and Vb with a lower side: the survey's value, kind and reference (from the transcription), the order of the witness, and how it is obtained (`route`: the paper's form, Chvátal and Harary's Lemma 4, the classical cell, an author's graph, or cited). The file has CRLF line endings. |
| `cells_DS1rev18_tables_III_XIII.csv` | The transcription of Tables IIIa to XIII made before any build (789 entries). |
| `VERIFICATION_LOG.md` | The runs behind this group: the tests of the checkers and the builds. |
| `checker_tests/` | The output of the checker tests on the final sources. |

## The checkers

Two independent exact checkers look at every color of every witness, and no symmetry reduction is used.

- When the forbidden graph is not complete, the checkers are `intake/subgraph/subg.c`, a backtracking subgraph
  search in C written here, and `intake/subgraph/subg_vf2.py`, networkx's VF2 matcher. Each reads the witness file
  itself, with its own reader.
- When the forbidden graph is complete, the checkers are the repository's `clique.c` and `gen0.c`. The graph is
  taken as complete by its edges, not its name, so C3 (which is K3) counts. The wrapper
  `check_subgraph_colormat.py` writes that color as a 0/1 matrix, and each of the two programs reads that matrix with
  its own reader. The registration first named subg.c and VF2 for every color; Amendment 2 (7 December) sets the
  clique checkers for a complete forbidden graph, because a general subgraph search for K_m in a dense color does not
  finish in practice (one K11 color on 39 vertices: subg.c stopped after 2 minutes and VF2 after 5, without an
  answer).

Both subgraph checkers were tested in two ways, and every check record published here was made after the full test, by
the same sources (each record lists their SHA-256; see `VERIFICATION_LOG.md` for the order of events).

- **Against brute force.** For every graph on 1 to 8 vertices (all 13,598 of them, from nauty's geng) and 94
  pattern graphs, `subg.c` and VF2 must count the same number of copies as a brute-force count over every injective
  map. Both find modes must agree with that count. There were 0 disagreements out of 1,278,212 graph and pattern
  pairs. A copy of the C checker with one deliberate bug was caught, which shows the test can fail.
- **On known values.** Both checkers re-derived five survey values exhaustively: R(K3,K3) = 6, R(C4,C4) = 6,
  R(K3,C4) = 7, R(K3,K4-e) = 7 and R(C5,C5) = 9. The last one covers all 274,668 graphs on 9 vertices.

The commands and the results on the final sources are in `checker_tests/` and `intake/subgraph/README.md`.

Every witness check also has these controls.

- In each color, a copy of that color's forbidden graph is planted on random vertices, and both checkers must find
  it. This is not possible in 16 of the 372 colors checked, all in the P3 rows of Table Va: there the forbidden
  graph has more vertices than the coloring, so it cannot be planted and cannot occur. Each such row says so in its
  `checks` column.
- In each color, the coloring is extended by one vertex in a way where theory says a copy must then exist, and both
  checkers must find it. There are three forms.
  - The new vertex is joined in color x to a whole clique K_(m-1) of color x. This makes a K_m, which contains every
    graph on m vertices.
  - For the 5-cycle coloring of R(C3,C3) and R(C4,C4), the new vertex is joined in color 0 to three consecutive
    vertices 0, 1, 2 of the 5-cycle: it closes a triangle with 0 and 1 and a C4 with 0, 1 and 2.
  - The new vertex is joined in one color to every vertex. When the cell's value is exact, the other color is
    unchanged, so the value itself forces a copy in the first color. Where that does not apply, the structure forces a copy (the check records give only the result; the reasons are these):
    - a C4 color: the new vertex and any vertex with two neighbors in that color close a C4;
    - a complete multipartite color (Chvátal and Harary): the new vertex is one more part, so the color contains
      K_n;
    - the complete color of a C4 cell R(C4, K_n): the C4-free color has at least R(C4, K_(n-1)) vertices (Table Vb:
      R(C4,K6) = 18, R(C4,K7) = 22, R(C4,K9) = 30, R(C4,K10) = 36, against 21, 25, 35 and 39 vertices), so the other
      color has a K_(n-1), and the new vertex makes it K_n; for K12 the added K3 gives one vertex more, joined to
      that K10 in the complete color.

## Labels

These are the registration's tiers.

- **VERIFIED**: every color was checked by both checkers, with the controls.
- **CITED**: the bound is in the survey, but no witness was built or found here.
- **CONJECTURE**: the survey marks the value as conjectured. It is recorded and not counted as a proven value.

One more label is used for a cell of these tables that is also a classical cell. **SAME AS CLASSICAL CELL**: R(C3, Kn)
is R(3, n). The row points to the classical cell in `table/cells.csv`, whose label and witness apply. It is not
checked again here.

## Tables Va and Vb on 6 December 2026

- **Table Va, 144 cells: all VERIFIED.** Every cell is an exact value from a published formula.
  - The witness is the coloring the papers print: two disjoint complete graphs K_a and K_b in one color, and the
    complete bipartite graph K_(a,b) between them in the other color.
  - Sources, with the sentence for each row quoted in `coverage.csv`:
    - Gerencsér and Gyárfás (1967) p.169, for two paths.
    - Faudree, Lawrence, Parsons and Schelp (1974) pp.273-275, Theorems 1 to 4, for a path against a cycle.
    - Faudree and Schelp (1974) pp.320, 328 and 329, Corollaries 1, 3 and 4, for two cycles.
    - Chartrand and Schuster (1971) p.996, Theorem 2, for C4 against a longer cycle (C6 to C10).
  - Each row uses a form its paper prints (`paper_form` in `build_V.py`). Three rows carry a note. R(C4,C5) and
    R(C4,C6) use a printed sentence just outside the range the paper states for it. R(C3,P3) uses the graph named in
    the proof of Theorem 1 of Faudree, Lawrence, Parsons and Schelp, a proof that takes the case (3,3) from their
    Proposition 2.
  - The two smallest cells use the 5-cycle coloring: R(C3,C3) and R(C4,C4).
- **Table Vb, 55 cells.**
  - **VERIFIED, 42 cells.**
    - **37 from Chvátal and Harary** (1972, p.338, Lemma 4, the survey's item 5.18.a). The witness for
      R(C_m, K_n) is n - 1 disjoint copies of K_(m-1) in color 0, with everything else in color 1.
    - **The C4 cells for K7 and K8**: the graphs printed as Figures 1 and 2 of Radziszowski and Tse (2002).
    - **The C4 cell for K10**: the graph H1 of Livinsky, Lange and Radziszowski, printed in arXiv:1310.3017.
    - **The C4 cell for K11**: Steven Van Overberghe's graph on House of Graphs.
    - **The C4 cell for K12**: Boza and Radziszowski's construction from the K11 graph.
  - **SAME AS CLASSICAL CELL, 10 cells**: the C3 cells.
  - **CITED, 3 cells**: C4 against K5, K6 and K9. No construction or file was used here; each row's notes say why.
  - **The conjectured value R(C9,K9) = 65** has a CONJECTURE row and a separate VERIFIED row for its lower bound,
    R(C9,K9) >= 65, by item 5.18.a. This is decision 1 of the registration.
  - **R(C8,K9), printed as 56.** The witness for the printed value has 55 vertices: in color 0, seven disjoint
    copies of K7 and one K6, with everything else in color 1. It is the lemma's coloring with one vertex removed.

## The authors' graphs for the C4 cells

- **Radziszowski and Tse (K7 and K8).** The author copy of the paper
  (https://www.cs.rit.edu/~spr/PUBL/paper42.pdf) has no readable text layer.
  - The two printed matrices were read from 220 dpi page images by `scripts/read_matrix_image.py`. It stops unless
    it finds exactly n rows of n digits.
  - Each matrix was then checked to be symmetric, with the edge count given in its caption (45 and 60), by
    `scripts/rat_to_colormat.py`.
  - The author copy states no license, so under rule 4 of the registration the two files are not stored. Each row
    lists the address and the SHA-256 of the coloring checked here, and the scripts rebuild it.
- **Livinsky, Lange and Radziszowski (K10).** H1 was read from the arXiv source file `liv_adj.tex` by
  `scripts/extract_lalr_h1.py`.
  - arXiv holds the paper under its non-exclusive license to distribute (the abstract page links it as "view
    license"), which gives no one else a license, so under rule 4 of the registration the file is not stored. The row lists its address and the SHA-256 of the coloring checked here, and the script rebuilds it.
- **Van Overberghe (K11).** His graph was read from https://houseofgraphs.org/api/graphs/44167 by
  `scripts/hog_to_colormat.py`.
  - No license is stated, so under rule 4 of the registration the file is not stored. The row lists its address
    and the SHA-256 of the coloring checked here.
  - The K12 witness contains the K11 graph, so it is not stored either. The script rebuilds both.

## Credit

On every row, the bound is credited to the people the survey cites for it. The construction is credited to the paper
it comes from, with the page. A file built here is "built here (MIT, this repository)", and the authors of the
construction keep the credit for it. Corrections and requests go through `CORRECTIONS.md`.

## Rerunning

`phase3/cells_V.csv` is written from the transcription by `python3 phase3/make_cells_V.py`.

Everything below is also done in one run, from the repository root, by `bash phase3/recheck_mac.sh 12` (12 parallel
parts; it fetches the author copy of Radziszowski and Tse, the arXiv e-print of Livinsky, Lange and Radziszowski
and House of Graphs 44167, and checks each against its SHA-256 or, for House of Graphs, its adjacency list).

The 144 Table Va colorings and the 37 colorings from Chvátal and Harary's lemma are built and checked by:

    gcc -O2 -Wall -o intake/subgraph/subg intake/subgraph/subg.c
    python3 phase3/build_V.py phase3/cells_V.csv BUILD/Va
    python3 phase3/build_Vb.py phase3/cells_V.csv BUILD/Vb

The checks of the larger Table Va colorings take a few minutes each with VF2. `build_Vb.py` lists the other Table Vb
rows without building them.

The five C4 colorings from the authors' graphs are made from the published sources by the scripts in `scripts/`
(each command was rerun on 6 December and gave the SHA-256 in `coverage.csv`; none of the five files is stored):

    pdftoppm -r 220 -f 9 -l 10 -png paper42.pdf pg          # https://www.cs.rit.edu/~spr/PUBL/paper42.pdf
    python3 phase3/scripts/read_matrix_image.py pg-09.png 21 620 270 1300 1110 > k7.txt
    python3 phase3/scripts/rat_to_colormat.py k7.txt 45 Vb_C4_K7_n21_RaT.colormat
    python3 phase3/scripts/read_matrix_image.py pg-10.png 25 560 270 1350 1275 > k8.txt
    python3 phase3/scripts/rat_to_colormat.py k8.txt 60 Vb_C4_K8_n25_RaT.colormat
    python3 phase3/scripts/extract_lalr_h1.py liv_adj.tex Vb_C4_K10_n35_H1_LaLR.colormat   # https://arxiv.org/e-print/1310.3017v1
    python3 phase3/scripts/hog_to_colormat.py graph44167.json K11.colormat K12.colormat     # https://houseofgraphs.org/api/graphs/44167

Each is then checked like any witness, for example:

    python3 intake/subgraph/check_subgraph_colormat.py Vb_C4_K7_n21_RaT.colormat C4/K7 OUT --extend=0:0-20:1 --extend=1:0-20:0

# Second group, Tables IIIa and IIIb (7 December 2026)

Tables IIIa (survey p.16) and IIIb (p.17) give R(G, H) where G and H are complete graphs K_k or complete graphs minus one edge,
K_k - e, and not both are complete. Their files are `coverage_III.csv` and `COVERAGE_III.md` (one row per cell with a lower
side), `witnesses/III/`, the check records `../intake/checks/2026-12-07_phase3_III_*/`, `build_III.py` (every witness, with
its source and page), `fetch_III.sh` (the published sources it reads, each checked against its SHA-256), `make_III.py`,
`run_III_mac.sh`, `checker_tests_III/` and `VERIFICATION_LOG_III.md`.

## How a color is checked here

- A color whose forbidden graph is K_k is checked by `clique.c` and `gen0`, as in Amendment 2.
- A color whose forbidden graph is K_k - e with k >= 4 is checked by the same two programs. A graph contains K_k - e
  exactly when two of its vertices have a K_(k-2) among their common neighbors, so for every pair of vertices with at
  least k - 2 common neighbors, each program is asked whether those common neighbors hold a K_(k-2). The registration
  keeps the existing clique checkers for complete graphs and complete graphs minus an edge. This way of using them was
  tested against a brute-force count on every graph with up to 8 vertices (`checker_tests_III/`).
- K3 - e is the path P3, and a color avoiding it is checked by `subg.c` and VF2, as for the paths of Table Va.
- The controls are as in Tables Va and Vb, a planted copy in each color and a one-vertex-larger coloring in each color.
  For an exact value the new vertex is joined in one color to every vertex, and the value forces a copy. For a bound it is
  joined in color c to a K_(k-1) of color c (forbidden K_k) or to a K_(k-1) - e of color c (forbidden K_k - e), and with the
  new vertex this is the forbidden graph.

## Tables IIIa and IIIb on 7 December 2026

- **75 cells VERIFIED** (70 in IIIa, 5 in IIIb; R(K3, K11 - e) is printed in both tables and has one witness).
  - 21 cells use the coloring of survey item 3.1.a (p.16): the color avoiding K3 - e is a perfect matching, and the other
    color is its complement.
  - 15 cells use constructions printed in papers, built here (R(K3, K11 - e) counts once in each table). They are the
    GF(16) cube graph and the 10-regular graph on 27 vertices (McNamara and Radziszowski), Radziszowski's Construction 1
    and circulant on Z30, the circulants on Z41 (Wang, Wang and Yan, as given by McKay, Piwakowski and Radziszowski) and
    Z54 (Goedgebeur and Radziszowski), the 21-vertex graph described by Radziszowski, and Exoo's two block circulants.
  - 3 cells use standard graphs, built here, K3,3, the Petersen graph and the Paley graph of order 9. The papers the survey
    cites for these cells (ChH2, Clan, ChH1) were not read here.
  - 2 cells use graphs printed in papers, built here from the print. They are the graph of Figure 1 of McKay, Piwakowski
    and Radziszowski and the graph6 string printed by Angeltveit.
  - 26 cells use Steven Van Overberghe's graphs (GPL-3.0, `third_party/circulant-Ramsey/`). 21 use a graph directly, and 5
    are built here from his 64-vertex graph by adding one vertex or a small witness.
  - 3 cells use the datasets of Robert Fidytek and Grzegorz Graff (CC BY 4.0, `third_party/fidytek/`), and 1 uses a
    graph from the supplementary page of David James, Elisha Kahan and Erik Rauer (JamKR).
  - 4 cells follow from witnesses of the classical table by monotonicity (survey item 3.1.b), because K5 is a subgraph of
    K6 - e and K15 of K16 - e. They use Exoo's (5,5) and (5,6) colorings, the repository's R(5,7) coloring and the R(3,15)
    coloring of Nagda, Raghavan and Thakurta.
- **4 cells CITED**: R(K4, K6 - e), R(K5, K4 - e), R(K6, K4 - e) and R(K3, K15 - e). No published construction or file of a
  coloring was found for them. A search for them would need the maintainer's agreement (registration, rule 3).
- **Not stored** (registration rule 4, no license that allows redistribution; arXiv's license to distribute
  Angeltveit's e-print is granted to arXiv only): the witnesses from MPR's Figure 1, Angeltveit's string, the JamKR graph and
  Exoo's (5,5) and (5,6) colorings. Their rows give the address and SHA-256, and `fetch_III.sh` with `build_III.py` rebuilds
  them.

Each bound is credited to the survey's reference for it. Each construction is credited to its source with the page, and
each file to whoever made it.

# Third group, Tables IVa, IVb and IVc (8 December 2026)

Table IVa (survey p.21) gives R(C4, K1,n), and Tables IVb and IVc (p.22) give R(G, H) for complete bipartite graphs G and
H. Their files are `coverage_IV.csv` and `COVERAGE_IV.md` (one row per cell with a lower side), `witnesses/IV/`, the check
records `../intake/checks/2026-12-08_phase3_IV*/`, `build_IV.py` (every witness, with its source and page), `fetch_IV.sh`
(it fetches the two papers and Van Overberghe's repository, and copies the House of Graphs files downloaded by hand;
`build_IV.py` checks each file against its SHA-256), `search_IV/` (the computer searches), `make_IV.py`,
`run_IV_mac.sh`, `checker_tests_IV/` and `VERIFICATION_LOG_IV.md`.

## How a color is checked here

- A color whose forbidden graph is K_s,t (the stars K1,t included) is checked by `kst.c` (C) and `kst_count.py` (Python),
  as in Amendment 3 of the registration. Each reads the color matrix itself and decides whether some s vertices have at
  least t common neighbors, which is exactly when the color contains K_s,t. Both were tested against a brute-force count on
  every graph with up to 8 vertices (`checker_tests_IV/`). networkx's VF2 did not finish on the larger patterns of these
  tables, which is why the registration was amended.
- C4 = K2,2, under either name, is checked by `subg.c` and VF2, as for the cycles of Table Va.
- The controls are as before, a planted copy in each color and a one-vertex-larger coloring in each color. For an exact
  value the new vertex is joined in one color to every vertex. For a bound it is joined in color c to s vertices of color c
  that have t - 1 common neighbors, and it becomes their t-th common neighbor. When no s vertices have t - 1 common
  neighbors, it is joined to t common neighbors of s - 1 vertices instead. Every color of every witness has this
  control.

## Tables IVa, IVb and IVc on 8 December 2026

- **153 cells VERIFIED** (39 in IVa, 71 in IVb, 43 in IVc). Some cells are printed in two tables, and each table has its
  own row: K2,6 against K2,2 to K2,5 in IVb and IVc, and C4 = K2,2 against K1,2 to K1,6 in IVa and IVb.
  - 6 use standard graphs in Table IVa (K3, the cycles C5 to C8 and the Petersen graph), and 6 use the polarity graphs ER_3,
    ER_4 and ER_5, whole or minus one absolute point (survey 3.3.2(d), Parsons).
  - 15 use constructions of Wu, Sun, Zhang and Radziszowski (Constructions 13 to 15, with G_4 read from their Table 1) and
    of Wu, Sun and Radziszowski (H22 to H24 from their H20, and H40 to H46 from the Hoffman-Singleton graph), built here.
    The graphs built by a stated rule were compared with the matrices the papers print (their Tables 4 to 7 and 9).
  - 6 use graphs of the House of Graphs (53036 and 56941 to 56945), the graphs H34 to H39 of Boza's Lemma 9. They
    were downloaded by hand on 8 December 2026. The site gives no license, so they are not stored here.
  - In Tables IVb and IVc: maximum matchings for K1,2 (survey 3.3.1), cycles for K1,3 (3.3.2(b)), the cube Q3, the Petersen
    graph and its complement, the Petersen graph minus two adjacent vertices, ER_2 and ER_3, Paley graphs of orders 9
    to 41 (3.3.2(g); the one of order 9 also for K2,3 against K1,5), and graphs from symmetric Hadamard matrices of
    orders 16 to 40 for R(K2,n, K2,n-1) (3.3.2(i); the derivation is written in `build_IV.py`, and the paper of Lortz
    and Mengersen was not read here).
  - 16 use Steven Van Overberghe's files in `RamseyGraphs/Bipartite` (GPL-3.0, `third_party/circulant-Ramsey/`).
  - 56 were found here by computer search, for the cells where no
    published construction or file was available here (for R(C4, K1,27), Wang's construction is known only through
    its mention by Wu, Sun and Radziszowski and was not read). They are circulant and 2-block circulant colorings
    (one with an extra vertex) found by exhaustive search, one coloring made by deleting points of ER_5, and colorings found by simulated
    annealing (`search_IV/README.md`). Each is credited
    "found here by computer search", and the bound stays credited to the survey's reference.
- **3 cells CITED**: R(C4, K1,41), R(K2,10, K2,4) and R(K2,11, K2,5). No published construction or file was available
  here, and the searches found no coloring. The Van Overberghe file for R(K2,11, K2,5) is empty.
- **Not stored**: the six House of Graphs graphs. Their rows give the graph number and SHA-256, and `build_IV.py` rebuilds
  them from the files in `SRC/hog/`.
- Five values are marked in the survey with an asterisk as unpublished results of Shao: R(K2,6, K1,6), R(K3,5, K2,3),
  R(K2,9, K2,5), R(K2,9, K2,6) and R(K2,9, K2,7). Their rows say so.

Each bound is credited to the survey's reference for it. Each construction is credited to its source with the page, and
each file to whoever made it.

## Tables VI, VII, VIII, IXa, IXb and X on 8 December 2026

- **204 cells VERIFIED** (38 in VI, 72 in VII, 32 in VIII, 50 in IXa, 4 in IXb, 8 in X).
  - 109 use disjoint cliques against the complete multipartite graph, as in survey item 5.18.a (Chvátal and Harary) or
    the theorem the row cites.
  - 11 use small standard graphs built here, namely C5, the Wagner graph C8(1,4), C5 with each vertex doubled, the cycle C8,
    the Petersen graph, the polarity graph ER_3 minus one absolute point, and Zhao and Wei's construction for R(F3,F3)
    (arXiv:2211.02338v2, Prop. 3.3).
  - 10 use the constructions of Lin and Peng (arXiv:1909.13533v3, pp.7-8), built here.
  - 18 use strongly regular graphs built here, namely Paley graphs of orders 9 to 41, the Kneser graphs K(6,2) and K(7,2), the
    rook graph K4 x K4, the Schlafli graph, the lines of PG(3,2), the Latin square graph L3(6), and for IXb the
    symplectic graphs Sp(6,2) and Sp(8,2) and the quadric graphs O^-(8,2) and O^+(8,2) (survey items 5.3.k and 5.3.l).
  - 12 use William J. Wesley's paper (arXiv:2410.03625v2, CC BY 4.0, `third_party/wesley-book-ramsey/`), namely the 2-block
    circulants of its Appendix A and the 2-block Cayley graph on GF(9) of its Theorem 2, built here, and three adjacency matrices it prints.
  - 15 use Steven Van Overberghe's files in `RamseyGraphs/Wheels` and `RamseyGraphs/Books` (GPL-3.0,
    `third_party/circulant-Ramsey/`), and 1 uses Gweneth McKinley's file for R(B3,B7) (CC BY 4.0,
    `third_party/ramsey-books-wheels/`).
  - 28 were found here by computer search, for the cells where no
    published construction or file was available here, and for VII B10/C4 and IXa B4/B9, whose cited constructions were
    not read here. Four are circulant colorings found by exhaustive search, and 24 were found by a SAT search
    (`search_VI_X/`, what was tried in `search_VI_X/ATTEMPTS.md`). Each is credited "found here by computer search", and
    the bound stays credited to the survey's reference.
- **8 cells CITED**, all in Table IXb. The strongly regular graphs on 45, 99, 143, 195, 209, 225, 243 and 280 vertices
  were not built here from a source read here. Their rows give the parameters.
- Reference slots printed "..." get the reference of the row's general formula (registration, decision 6), and
  abbreviations are expanded as the survey's notes and captions expand them. `survey_ref_from` on each row says which.

## How a color is checked here

- A color whose forbidden graph is a book B_n with n >= 2 (B2 = K4 - e included) is checked by `book.c` (C) and
  `book_count.py` (Python), as in Amendment 4 of the registration. Each reads the color matrix itself and decides
  whether some edge of the color has n common neighbors in it, which is exactly when the color contains B_n.
- A color whose forbidden graph is a wheel, a fan or a cycle is checked by `subg.c` and by `sat_sub.py`, a SAT encoding of
  subgraph search solved by CaDiCaL, in place of VF2, which did not finish on the larger patterns of these tables.
- A complete forbidden graph, under any name (B1 = W3 = F1 = K3, W4 = K4), is checked by `clique.c` and `gen0`.
- The new programs were tested against a brute-force count on every graph with up to 8 vertices (`checker_tests_VI_X/`).
- The controls are as before, a planted copy in each color and a one-vertex-larger coloring in each color. For an exact
  value the new vertex is joined in one color to every vertex. For a bound it is joined in color c to the vertices that
  complete a copy. A copy of the pattern minus one vertex is found in color c, and the new vertex is joined to the
  images of that vertex's neighbors (for a book, to the two ends of an edge with n - 1 common neighbors). Every color of
  every witness has this control.

# Fifth group, Tables XII and XIII (9 to 12 December 2026)

Table XII (survey p.61) gives R(Cm, Cn, Ck) in three colors, and Table XIII (p.62) gives Rk(Cm) for k colors. Their files
are `coverage_XII_XIII.csv` and `COVERAGE_XII_XIII.md` (one row per cell), `witnesses/XII_XIII/`, the check records
`../intake/checks/2026-12-09_phase3_XII*/` and `../intake/checks/2026-12-09_phase3_XIII*/`, `build_XII_XIII.py` (every
witness, with its source and page), `controls_XII_XIII.py`, `search_XII_XIII/` (the computer searches), `make_XII_XIII.py`,
`run_XII_XIII_mac.sh`, `checker_tests_XII_XIII/` and `VERIFICATION_LOG_XII_XIII.md`.

## Tables XII and XIII

- **Table XII, 34 cells VERIFIED**, that is the table's 32 cells and the three values R(C4,C4,Ck), k = 8, 9, 10, printed in
  its general-results column, less R(C3,C3,C3), which is a classical cell.
  - 20 use small constructions built here and checked here. 9 blow up K4, 8 put two cliques with added vertices side
    by side, and 3 blow up the pentagon coloring of K5. They are not taken from the cited papers. Tse3, LidP and We3
    print no colorings for these cells, and no open copy of SunYWLX was found. Rao's thesis prints a coloring of K12
    found by computer for (C3,C4,C5) (p.31); it was checked here and is cited on that row but not stored, since the
    thesis carries no license. Each row describes its coloring.
  - 2 use the coloring printed by Yang and Rowlinson (JCMCC 11, Table 4, p.216, CC BY 4.0,
    `third_party/yang-rowlinson-jcmcc-11/`) for (C5,C5,C5) and by Faudree, Schelten and Schiermeyer (Discussiones
    Mathematicae Graph Theory 23, Example 1, p.142) for (C5,C5,C5) and (C7,C7,C7), built here.
  - 6 use the colorings printed in Figures 2.1, 2.2 and 2.3 of Sun, Yang, Lin and Zheng (Ars Combinatoria 84, pp.3-11,
    CC BY 4.0, `third_party/sun-ars-combinatoria-84/`), transcribed here.
  - 1 (R(C6,C6,C6)) uses Lemma 2 of Sun, Yang, Jiang, Lin and Shi (Ars Combinatoria 84, pp.333-343, CC BY 4.0), the
    coloring of K11 of their Figure 3, built here.
  - 1 (R(C8,C8,C8)) uses Theorem 2 of Dzido, Nowik and Szuca (Electronic Journal of Combinatorics 12, #N13), built here.
  - 1 (R(C3,C3,C4)) uses the coloring of K16 in the proof of Theorem 1 of Exoo and Reynolds (Discrete Mathematics 71,
    p.122), built here.
  - 1 (R(C4,C4,C4)) uses the coloring of Lazebnik and Woldar (Journal of Combinatorial Theory B 79, Theorem 1, p.175)
    with q = 3. The survey credits the cell to BiaS, which was not read here, and in item 6.3.2.b credits the bound
    k^2 + 2 for odd prime powers k to Lazebnik and Woldar.
  - 2 were found here by a SAT search (`search_XII_XIII/`), for the
    cells (C3,C4,C4) and (C4,C6,C6). No open copy of Schu was found, and Tse3 says that its colorings are available from
    the author. Each is credited "found here by computer search", and the bound stays credited to the survey's
    reference.
- **Table XIII, 12 cells VERIFIED.** 6 (C5 and C7 for k = 4, 5, 6) use the doubling construction behind the lower bound
  that the survey's item 6.3.2.l states and credits to Bondy and Erdos (built here; their paper states the bound on
  p.53 without describing a construction), 4 (C6 and C8 for k = 4, 5) use
  Lemmas 1 and 2 of Sun, Yang, Jiang, Lin and Shi, 1 (C4 for k = 4) uses the coloring of Theorem 4 of Lazebnik and
  Mubayi (Advances in Applied Mathematics 28, pp.547-549) with q = 4, and 1 (C4 for k = 5) uses Lazebnik and Woldar's
  coloring with q = 5. The largest witness has 192 vertices.
- **11 cells are rows elsewhere** and are not counted twice. R(C3,C3,C3) and the four C3 cells of Table XIII are the
  classical cells Rk(3) of `table/cells.csv`. The five k = 3 cells of Table XIII are the diagonal cells of Table XII.
  R6(C4) is the cell `C4,C4,C4,C4,C4,C4` of `table/cells.csv`, entered by intake on 9 December 2026 with a witness on 36
  vertices; the construction behind the survey's 34 [Ex22] was not looked up here.
- Table XIII prints no references. Its rows take them from item 6.3.2.a (pp.62-63) and, where that item points there,
  from items 6.3.2.e, 6.3.2.f and 6.3.2.l. `survey_ref_from` on each row says which.

## How a color is checked here (Tables XII and XIII)

- A color avoiding C3 is checked by `clique.c` and `gen0`. A color avoiding a cycle other
  than C3 is checked by `subg.c` and `sat_sub.py`. For an odd cycle in a color that is bipartite, `bipartite.c` and
  `bipartite.py` are the two checkers (registration, Amendment 5), since an odd cycle cannot occur in a bipartite graph;
  in a trial, the 7-cycle search of `subg.c` had no answer after 170 s on the top color of the 96-vertex witness. Both
  programs were tested against a brute-force reference on every graph with up to 8 vertices
  (`checker_tests_XII_XIII/`).
- Planted copies are found in every color, as for the other tables. In the one-vertex-larger control the new vertex is
  joined in color c to the two ends of a path on m - 1 vertices of color c, which closes a cycle of length m
  (`controls_XII_XIII.py`).

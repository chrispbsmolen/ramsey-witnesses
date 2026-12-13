## Phase 3: the survey's other tables (from 6 December 2026)

Phase 3 extends the repository to the survey's Tables IIIa to XIII, its other two-color tables and its cycle tables, for graphs that are not complete (paths, cycles, wheels, books, fans, complete bipartite graphs and others), following `registration/REGISTRATION_phase3.md`. Each group of tables is published on its own. The first group, Tables Va (paths and cycles) and Vb (cycles against complete graphs), is in `phase3/`:

- Table Va: all 144 cells VERIFIED. 142 use the constructions printed by Gerencsér and Gyárfás; Faudree, Lawrence, Parsons and Schelp; Faudree and Schelp; and Chartrand and Schuster. Three of these rows carry a note. R(C4,C5) and R(C4,C6) use a printed sentence just outside the range the paper states for it. R(C3,P3) uses the graph named in the proof of Theorem 1 of Faudree, Lawrence, Parsons and Schelp, a proof that takes the case (3,3) from their Proposition 2. R(C3,C3) and R(C4,C4) use the 5-cycle coloring.
- Table Vb: 42 cells VERIFIED (37 by Chvátal and Harary's Lemma 4, and five C4 cells from the graphs of Radziszowski and Tse, Livinsky, Lange and Radziszowski, Van Overberghe, and Boza and Radziszowski), 10 cells that are classical cells (R(C3, Kn) = R(3, n)), and 3 cells CITED. The conjectured value R(C9,K9) = 65 has its own row, and its lower bound is VERIFIED.

A new pair of exact subgraph checkers (`intake/subgraph/`) was tested against a brute-force count on every graph with up to 8 vertices, and every published check record was made after that test, by the same sources. Every row, with its source and page, is in `phase3/coverage.csv` and `phase3/COVERAGE.md`.

The second group, Tables IIIa and IIIb (complete graphs against complete graphs minus one edge, 7 December 2026), has 75
cells VERIFIED and 4 CITED, in `phase3/coverage_III.csv` and `phase3/COVERAGE_III.md`. A color avoiding K_k - e is
checked by the repository's two clique checkers through common neighborhoods, tested against a brute-force count on
every graph with up to 8 vertices. Witnesses come from survey item 3.1.a, constructions printed in papers, three
standard graphs built here (K3,3, the Petersen graph and the Paley graph of order 9, whose cited papers were not read here),
Steven Van Overberghe's graphs (GPL-3.0), the datasets of Robert Fidytek and Grzegorz Graff (CC BY 4.0), other published
files and witnesses of the classical table, each credited on its row.

The third group, Tables IVa, IVb and IVc (C4 against stars, and complete bipartite graphs against each other, 8 December
2026), has 153 cells VERIFIED and 3 CITED, in `phase3/coverage_IV.csv` and `phase3/COVERAGE_IV.md`. A color avoiding
K_s,t other than C4 = K2,2 is checked by two new exact programs that count common neighborhoods (registration,
Amendment 3), tested against a brute-force count on every graph with up to 8 vertices; a color avoiding C4 is checked by
`subg.c` and VF2. Witnesses come from constructions printed by Wu, Sun, Zhang and
Radziszowski and by Wu, Sun and Radziszowski, standard graphs and polarity graphs built here, symmetric Hadamard
matrices, Steven Van Overberghe's graphs (GPL-3.0), six House of Graphs graphs (not stored) and, for 56 cells for which no
published construction or file was available here, computer searches (`phase3/search_IV/`), each credited on its row.

The fourth group, Tables VI, VII, VIII, IXa, IXb and X (wheels and books against cycles, wheels against wheels, books
against books and fans against fans, 8 December 2026), has 204 cells VERIFIED and 8 CITED, in
`phase3/coverage_VI_X.csv` and `phase3/COVERAGE_VI_X.md`. A color avoiding a book is checked by two new counting programs,
and a color avoiding a wheel, a fan or a cycle by `subg.c` and a SAT encoding (registration, Amendment 4), all tested
against a brute-force count on every graph with up to 8 vertices. Witnesses come from disjoint cliques (survey item
5.18.a), constructions of Lin and Peng, Zhao and Wei and William J. Wesley, strongly regular graphs built
here, Steven Van Overberghe's graphs (GPL-3.0), a graph of Gweneth McKinley (CC BY 4.0) and, for 28 cells, computer
searches (`phase3/search_VI_X/`), each credited on its row.

The fifth group, Tables XII and XIII (three-color cycle numbers R(Cm,Cn,Ck) and multicolor cycle numbers Rk(Cm), 9 to
12 December 2026), has 46 cells VERIFIED, in `phase3/coverage_XII_XIII.csv` and `phase3/COVERAGE_XII_XIII.md`. Eleven
more cells of these tables are rows elsewhere and are not counted twice. The C3 cells are the classical cells Rk(3), the
k = 3 cells of Table XIII are the diagonal cells of Table XII, and R6(C4) is the cell entered by intake. A color
avoiding C3 is checked by `clique.c` and `gen0`. A color avoiding a longer cycle is checked
by `subg.c` and the SAT encoding, and an odd cycle in a bipartite color by two bipartiteness tests (registration,
Amendment 5). These last four programs were tested against a brute-force count on every graph with up to 8 vertices.
Witnesses come from the colorings printed by Sun, Yang, Lin and Zheng and the construction of Sun, Yang, Jiang, Lin and
Shi (both CC BY 4.0), the coloring printed by Yang and Rowlinson (CC BY 4.0), the example of Faudree, Schelten and Schiermeyer,
the constructions of Dzido, Nowik and Szuca, of Exoo and Reynolds, of Lazebnik and Woldar and of Lazebnik and Mubayi,
the doubling construction behind the survey's item 6.3.2.l, blow-ups of small colorings, two copies of a clique with
added vertices and, for 2 cells, computer searches (`phase3/search_XII_XIII/`), each credited on its row.

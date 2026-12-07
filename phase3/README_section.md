## Phase 3: the survey's other tables (6 December 2026)

Phase 3 extends the repository to the survey's Tables IIIa to XIII, its other two-color tables and its cycle tables, for graphs that are not complete (paths, cycles, wheels, books, fans, complete bipartite graphs and others), following `registration/REGISTRATION_phase3.md`. Each group of tables is published on its own. The first group, Tables Va (paths and cycles) and Vb (cycles against complete graphs), is in `phase3/`:

- Table Va: all 144 cells VERIFIED. 142 use the constructions printed by Gerencsér and Gyárfás; Faudree, Lawrence, Parsons and Schelp; Faudree and Schelp; and Chartrand and Schuster. Two of these, R(C4,C5) and R(C4,C6), use a printed sentence just outside the range the paper states for it, and their rows say so. R(C3,C3) and R(C4,C4) use the 5-cycle coloring.
- Table Vb: 42 cells VERIFIED (37 by Chvátal and Harary's Lemma 4, and five C4 cells from the graphs of Radziszowski and Tse, Livinsky, Lange and Radziszowski, Van Overberghe, and Boza and Radziszowski), 10 cells that are classical cells (R(C3, Kn) = R(3, n)), and 3 cells CITED. The conjectured value R(C9,K9) = 65 has its own row, and its lower bound is VERIFIED.

A new pair of exact subgraph checkers (`intake/subgraph/`) was tested against a brute-force count on every graph with up to 8 vertices, and every published check record was made after that test, by the same sources. Every row, with its source and page, is in `phase3/coverage.csv` and `phase3/COVERAGE.md`.

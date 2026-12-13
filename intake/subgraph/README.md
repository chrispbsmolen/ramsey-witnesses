# Subgraph checkers (phase 3)

Phase 3 covers graph Ramsey numbers R(G, H) for graphs that are not complete: cycles, paths, wheels,
books, fans, complete bipartite graphs and others. A witness coloring must have no copy of G in one
color and no copy of H in the other. Here a copy means a subgraph, which need not be induced.
`registration/REGISTRATION_phase3.md` asks for two independent exact checkers, each with its own file
reader, tested against brute force before they check any witness.

| File | What it is |
|---|---|
| `subg.c` | Checker (a): a backtracking search in C. It works on bitset adjacency and orders pattern vertices by how many neighbors are already placed. It has its own graph6 and color-matrix readers. Every copy it reports is re-checked against the raw edge list before it prints. |
| `subg_vf2.py` | Checker (b): networkx's VF2 matcher (`subgraph_monomorphisms_iter`), with its own readers. |
| `patterns.py` | Survey names mapped to graphs: Kk, Kk-e, Kk-tP2, Km,n, Ck, Pk, Wk (k vertices, Wk = K1 + C(k-1); and the survey's W3 is K3), Bk = K2 + kK1, Fk = K1 + kK2, Q3, and tG. The definitions are quoted from DS1 rev. 18, Section 1. The self-test compares every family with a reference graph made in the test (a networkx generator's graph, or one put together from the definition) and with the survey identities (C4 = K2,2, B2 = K4-e, W3 = K3, W4 = K4, ...). |
| `test_small.py` | For every graph on 1 to 8 vertices (nauty geng, 13,598 graphs) and 94 patterns, it compares three things: the number of copies counted by `subg.c`, the number counted by VF2, and a brute-force count over every injective map. It also checks both find modes and every map they report. |
| `test_known.py` | Re-derives five survey values exhaustively with both checkers: R(K3,K3)=6, R(C4,C4)=6, R(K3,C4)=7, R(K3,K4-e)=7 and R(C5,C5)=9. The last one covers all 274,668 graphs on 9 vertices. |
| `check_subgraph_colormat.py` | Checks one witness. It runs both checkers on every color. For a complete forbidden graph (taken by its edges, so C3 counts as K3) it uses the repository's `clique.c` and `gen0.c` instead, writing that color as a 0/1 matrix that each reads with its own reader, as Amendment 2 of the registration sets (a general subgraph search for a complete graph in a dense color does not finish in practice). For K_k - e with k >= 4 (Tables III) it uses the same two programs: for every pair of vertices with at least k - 2 common neighbors in that color, each program is asked whether those common neighbors hold a K_(k-2). K3 - e, the path P3, stays with `subg.c` and VF2. For a complete bipartite K_s,t, stars K1,t included (Tables IV), it uses `kst.c` and `kst_count.py`, as Amendment 3 sets; C4 = K2,2, under either name, stays with `subg.c` and VF2. With `--tables-VI-X` (Tables VI to X, Amendment 4), a book B_n with n >= 2 (taken by its edges, so B2 = K4 - e counts) goes to `book.c` and `book_count.py`, and any other pattern that is not complete to `subg.c` and `sat_sub.py` in place of VF2. With `--tables-XII-XIII` (Tables XII and XIII, Amendment 5), a cycle that is not C3 goes to `subg.c` and `sat_sub.py`, and an odd cycle C_m (m >= 5) in a color that both `bipartite.c` and `bipartite.py` find bipartite has no copy, so those two are its checkers. It records a planted-copy control for each color and, with `--extend` (a range a-b or a list of vertices), a one-vertex-larger control. Results go to `checks.jsonl`. |
| `test_kme.py` | Compares the K_k - e check, by each of the two clique programs, with the brute-force count of `test_small.py` on every graph on 1 to 8 vertices for k = 4 to 8. |
| `kst.c`, `kst_count.py` | The K_s,t check (registration, Amendment 3): two independent programs, in C and in Python, each with its own reader of the color matrix. Each decides whether some s vertices have at least t common neighbors in the color, which holds exactly when the color contains K_s,t. |
| `test_kst.py` | Compares `kst.c` and `kst_count.py` with the brute-force count of `test_small.py` on every graph on 1 to 8 vertices for K1,t (t = 2 to 7), K2,t (t = 3 to 6) and K3,t (t = 3 to 5). |
| `book.c`, `book_count.py` | The book check (registration, Amendment 4), two independent programs, in C and in Python, each with its own reader of the color matrix. Each decides whether some edge of the color has at least n common neighbors in it, which holds exactly when the color contains B_n. |
| `sat_sub.py` | The second checker for wheels, fans and cycles in Tables VI to X (Amendment 4) and for cycles other than C3 in Tables XII and XIII (Amendment 5), except an odd cycle in a bipartite color, which `bipartite.c` and `bipartite.py` check instead. It writes subgraph search as a SAT problem (one variable for each pattern vertex and host vertex; each pattern vertex goes somewhere, no two to the same host vertex, and pattern edges go to host edges) and solves it with CaDiCaL 1.5.3 through python-sat 1.9.dev26. Every map it reports is re-checked against the host's edges. |
| `bipartite.c`, `bipartite.py` | The bipartiteness check (registration, Amendment 5), two independent programs, in C (breadth-first) and in Python (depth-first), each with its own reader of the color matrix. An odd cycle cannot occur in a bipartite graph. |
| `test_book.py`, `test_sat.py` | Compare `book.c` and `book_count.py` (B2 to B6), and `sat_sub.py` (the 94 patterns of `test_small.py`), with the brute-force count of `test_small.py` on every graph on 1 to 8 vertices. |
| `test_bipartite.py` | Compares `bipartite.c` and `bipartite.py` with a brute-force reference (no copy of C3, C5 or C7) on every graph on 1 to 8 vertices. |
| `run_mac.sh`, `merge_chunks.py` | Run all the tests at once (with `test_kme.py`, `test_kst.py`, `test_book.py`, `test_sat.py` and `test_bipartite.py`) and split the 8-vertex tests across several cores. |

## Build and run

    gcc -O2 -Wall -o intake/subgraph/subg intake/subgraph/subg.c
    gcc -O2 -Wall -o intake/subgraph/kst intake/subgraph/kst.c
    gcc -O2 -Wall -o intake/subgraph/book intake/subgraph/book.c
    gcc -O2 -Wall -o intake/subgraph/bipartite intake/subgraph/bipartite.c
    python3 intake/subgraph/patterns.py
    python3 intake/subgraph/test_small.py GENG OUTDIR 8
    python3 intake/subgraph/test_known.py GENG OUTDIR
    python3 intake/subgraph/check_subgraph_colormat.py FILE C4/K3/K3 OUTDIR

`GENG` is nauty's geng. Here it was built from the nauty 2.8.8 source that ships inside the pynauty
2.8.8.1 source package (sha256 454d3b0e605d649d13478afb090daef4a152f15c4a337a391fe69fded7e683f2).
Its counts of graphs on 1 to 8 vertices are 1, 2, 4, 11, 34, 156, 1044 and 12346 (OEIS A000088).
The package is not in this repository. `run_mac.sh` expects it beside the script; fetch it from PyPI first:

    curl -L -O https://files.pythonhosted.org/packages/source/p/pynauty/pynauty-2.8.8.1.tar.gz

## Limits

- VF2 does no degree pruning. On large hosts with large sparse patterns it can be slow. For complete bipartite
  patterns such as the star K1,40 this is why Amendment 3 uses `kst.c` and `kst_count.py`. Other such cases would be
  logged as PARTIAL under kill criterion 3 until a second checker that can finish them is added.
- No symmetry reduction is used yet. Any reduction will follow phase-2 Amendments 1, 5 and 10.

## Result of the tests

On the final sources, all 13,598 graphs on 1 to 8 vertices against 94 patterns (1,278,212 pairs) gave 0
disagreements among `subg.c`, VF2 and the brute-force count. All five known values were re-derived. The output is
in `phase3/checker_tests/`. The runs before Tables III, IV and VI to X, with `test_kme.py`, `test_kst.py`, `test_book.py` and
`test_sat.py`, are in `phase3/checker_tests_III/`, `phase3/checker_tests_IV/` and `phase3/checker_tests_VI_X/`.

# Phase 3 verification log, Tables IVa, IVb and IVc

Times are Chicago time. "Cloud" is a Linux workspace with 2 cores. "Mac" is Christopher Smolen's computer (Apple M4 Max), where
a job runs only when he starts it.

## The K_s,t check (registration, Amendment 3)

- **7 Dec, cloud.** networkx's VF2 did not finish on the larger complete bipartite patterns of these tables. K2,10 in the
  Paley graph of order 37 had no answer after 110 s, while `subg.c` answered in 6.6 s. K1,41 on 48 vertices was stopped
  after about 2 minutes without an answer. `kst.c` (C) and `kst_count.py` (Python) were written to decide whether some s
  vertices of a color have at least t common neighbors, which is exactly when the color contains K_s,t. `test_kst.py`
  compared both with a brute-force count on every graph on 1 to 7 vertices for K1,2 to K1,7, K2,2 to K2,6 and K3,3 to
  K3,5. There were 17,528 pairs and 0 disagreements. Christopher Smolen approved Amendment 3 at 20:57; in it C4 stays
  with `subg.c` and VF2.
- **7 Dec, cloud.** The checker's `--extend` option failed on a list of one vertex (it read a single number as a range).
  It now reads a single number as a list of one.
- **8 Dec 14:11 to 14:23, Mac, 12 cores: the full checker test** (`intake/subgraph/run_mac.sh 12`, output in
  `checker_tests_IV/`). 1 to 7 vertices 117,688 pairs and 8 vertices 1,160,524 pairs, 0 disagreements among `subg.c`, VF2
  and brute force. Known values PASS. `test_kme.py` gave 67,990 pairs and 0 disagreements. `test_kst.py`, on every graph
  on 1 to 8 vertices for K1,2 to K1,7, K2,3 to K2,6 and K3,3 to K3,5, gave 176,774 pairs, 80,426 with a copy, and 0
  disagreements. No compiler warnings.

## The witnesses

- **7 Dec, cloud.** `phase3/build_IV.py` was written. Before any check record was kept, each built coloring was checked by
  an independent brute-force count of common neighborhoods written for this purpose.
  - Two routes in the step-0 inventory were wrong. "G_q minus two absolute points" for R(C4, K1,8) and R(C4, K1,24)
    leaves their common neighbor with degree q - 1. These two cells were searched instead.
  - Graphs built by a rule stated in Wu, Sun and Radziszowski (H21 to H24, H41) were compared with the matrices printed in
    that paper (Tables 4 to 7 and 9) and agreed. G_3 and G_4, read from Table 1 of Wu, Sun, Zhang and Radziszowski, are
    isomorphic to the polarity graphs ER_3 and ER_4 built here.
- **7 Dec, cloud: the searches.** These cover the cells for which no published construction or file was available here, as Christopher
  Smolen decided that evening. The programs are in `search_IV/`. 56 colorings were found. No coloring was found for
  R(C4, K1,41) on 48 vertices: deletions of ER_7 and of the Hoffman-Singleton graph with added matchings were exhausted, and
  annealing failed. None was found for R(K2,10, K2,4) on 23 vertices or R(K2,11, K2,5) on 27 vertices, after exhaustive
  circulant and 2-block circulant searches with and without one more vertex, every one-vertex extension of the 52 2-block
  circulant colorings on 26 vertices, and annealing runs of 25 minutes each. These three cells are CITED.
- **8 Dec 04:41.** Christopher Smolen downloaded House of Graphs graphs 53036 and 56941 to 56945 by hand. The site's
  robots.txt disallows automated fetching, and its Help page says downloads are "for further personal use". Their SHA-256
  are pinned in `build_IV.py`, and they are not stored here.
- **8 Dec 04:45, Mac, first run.** The checker test and all 153 witnesses passed. Reading the records showed that color 0
  of R(K2,10, K2,6) had no one-vertex-larger control, because no two of its vertices have 9 common neighbors. The
  registration asks for that control in every color. When the first form is not available, the control now joins the new
  vertex to t common neighbors of s - 1 vertices. The page references to Wu, Sun, Zhang and Radziszowski were corrected
  to the PDF pages of the author copy. These records are not published.
- **8 Dec 10:20, Mac, second run.** The checker test and all 153 witnesses passed, with every control. A fresh check of
  the push that followed found that the 20 colors named "K2,2" in Tables IVb and IVc (the graph C4 under its other name)
  had gone to `kst.c` and `kst_count.py`, because the checker chose its programs by the name. The result was exact either
  way, but Amendment 3 keeps C4 with `subg.c` and VF2, so the checker now treats K2,2 as C4, and `test_kst.py` no longer
  includes K2,2. The same check found text faults (a table number off by one for H22 to H24, a note on the House of Graphs
  rows, a README license sentence, British spelling in code comments), all corrected. These records are not published.
- **8 Dec 14:23:06 to 14:23:18, Mac, 12 parts: the published check records** (`phase3/run_IV_mac.sh 12`, after the checker
  test of 14:11 on the same sources). Van Overberghe's repository was cloned in the run. The two Wu PDFs were the copies
  fetched on 7 December from their published addresses, and the six House of Graphs files were Christopher Smolen's
  downloads. Each file matched its SHA-256 in `build_IV.py`. 153 witnesses, all PASS. There were 306 no-copy checks, 247
  by `kst.c` and `kst_count.py` (79 stars, 131 K2,t with t >= 3, 37 K3,t) and 59 by `subg.c` and VF2 (39 named C4, 20
  named K2,2). There were 299 planted copies found (the pattern does not fit in seven witnesses with 3 to 7 vertices) and
  306 one-vertex-larger controls found. `make_IV.py` rebuilt every witness byte for byte from `build_IV.py` and the run's
  sources.
- **8 Dec, after the published run.** Only comments in `build_IV.py` changed: a reference to a private working file was
  removed, and the docstring now says which search colorings are stored and how the sources reach SRC, and its Usage line
  separates the --only list with ";" as the code does. So its SHA-256 differs from the one in the run's log. `make_IV.py`
  was run again on the same build and sources and rebuilt every witness byte for byte.
- **8 Dec, with the Table VI to X push.** The docstring of `build_IV.py` was made exact in four places (the part file
  names, --no-check, the House of Graphs files copied only from CACHE/hog, pages named where a source has them). Only
  that comment changed.

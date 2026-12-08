# Phase 3 verification log, Tables IIIa and IIIb

Times are Chicago time. "Cloud" is a Linux workspace with 2 cores. "Mac" is Christopher Smolen's computer (Apple M4 Max), where
a job runs only when he starts it.

## The K_k - e check

- **7 Dec, cloud.** `run_kme_pair` in `intake/subgraph/check_subgraph_colormat.py` decides whether a color contains K_k - e
  (k >= 4) with `clique.c` and `gen0`, asking each whether the common neighbors of a pair of vertices hold a K_(k-2). On
  900 random graphs on 4 to 10 vertices with k = 4, 5, 6, both programs agreed with networkx's VF2 matcher in every case
  (295 with a copy). `test_kme.py` then compared both programs with a brute-force count on every graph on 1 to 8 vertices
  for k = 4 to 8. There were 67,990 pairs and 0 disagreements.
- **7 Dec 18:17 to 18:24, Mac, 12 cores: the full checker test** (`intake/subgraph/run_mac.sh 12`, output in
  `checker_tests_III/`). 1 to 7 vertices 117,688 pairs and 8 vertices 1,160,524 pairs, 0 disagreements among `subg.c`, VF2
  and brute force. Known values PASS. `test_kme.py` gave 67,990 pairs, 16,030 with a copy, 0 disagreements. No compiler
  warnings.

## The witnesses

- **7 Dec, cloud.** `phase3/build_III.py` built 74 witnesses for the 75 cells with a witness. Each was checked by the
  repository's checker, with all controls, and all passed. Before that, a first build was looked at with an independent
  networkx check, which found five witnesses with their colors the wrong way round (the three from the Fidytek and Graff files, the
  one from Van Overberghe's J4K9n40.g6 and the one from the repository's R(5,7) graph). They were corrected before any
  check record was kept.
- **7 Dec 14:37, Mac, first run.** The checker test passed. The build stopped before any witness was checked, because the
  text layer of MPR's PDF joins a page number to one label of Figure 1 ("6" and "30:" read as "630:"). The reader now
  takes the labels in order and accepts a label that ends with the expected number, and the symmetry test catches any
  misreading. The rebuilt graph is byte for byte the one read earlier with pdftotext.
- **7 Dec 14:51, Mac, second run.** The checker test passed. The build stopped because the Most Wiedzy site was under
  maintenance and returned a web page instead of the two Fidytek and Graff zip files. `fetch_III.sh` now stops on an HTTP error or a
  file that is not a zip, and it takes a folder of files fetched earlier. Every file is still checked against its SHA-256
  (for the zips, the SHA-256 of the member used).
- **7 Dec 18:24:34 to 18:25:46, Mac, 12 parts: the published check records** (`phase3/run_III_mac.sh 12`, after the checker test of 18:17
  on the same sources). Van Overberghe's repository was cloned in the run. The other seven files were the copies fetched
  that day between 10:38 and 10:41 from their published addresses, each matching its SHA-256 in `build_III.py`.
  74 witnesses, all PASS. There were 148 no-copy checks, 146 planted copies found (the two colors of the 2-vertex
  R(K3 - e, K3 - e) witness cannot hold a P3) and 148 one-vertex-larger controls found. 126 colors were checked by
  `clique.c` and `gen0` (40 K_k, 86 K_k - e) and 22 by `subg.c` and VF2 (K3 - e). The slowest single check was 22 s
  (`clique.c` on the K9 - e color of R(K5, K9 - e) on 120 vertices). Every witness is byte for byte the one built in the
  cloud.
- **After that run.** `phase3/make_III.py` writes the coverage from the run's records and takes each row's construction,
  source and credit text from `build_III.py`. It rebuilds every witness from the sources and stops unless each is byte for
  byte the one the Mac run checked. Only that text changed in `build_III.py` after the run: pages were checked against the
  papers, credit for the five witnesses built from Van Overberghe's graph was set to his license, and the JamKR authors were
  named. After the first fresh check the same text was corrected again: survey pages, a full description on every row,
  the Fidytek and Graff credit, the MPR author-copy citation ("MPR, author copy
  users.cecs.anu.edu.au/~bdm/papers/rk3j10.pdf, pp.6-7") and "1 vertex" for "1 vertices". Neither the builds nor the checks read that text.

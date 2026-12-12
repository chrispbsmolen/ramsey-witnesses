# Phase 3 verification log, Tables XII and XIII

Times are Chicago time. "Cloud" is a Linux workspace with 2 cores. "Mac" is an Apple M4 Max computer.

## Sources and witnesses

- **9 Dec, cloud.** The step-0 inventory listed 62 entries for the two tables. Sun, Yang, Lin and Zheng (Ars
  Combinatoria 84, CC BY 4.0) print three colorings in their Figures 2.1, 2.2 and 2.3. They were transcribed from the
  drawings, and in each figure the transcribed color graphs cover every edge of the complete graph exactly once and
  agree with the drawings. Sun, Yang, Jiang, Lin and Shi (Ars Combinatoria 84, CC BY 4.0) give the construction of
  their Lemmas 1 and 2, built here. Dzido, Nowik and Szuca (Electronic Journal of Combinatorics 12, #N13) give the
  construction of their Theorem 2, built here for R(C8,C8,C8). The odd-cycle cells of Table XIII use the doubling
  construction behind the lower bound that the survey's item 6.3.2.l states and credits to Bondy and Erdos. Other
  Table XII cells use blow-ups of the pentagon coloring of K5 or of K4, or two copies of a clique with added vertices.

- **10 Dec, cloud and browser.** On 9 December these texts said that no open copy was found of ExRe, Schu, Tse3, BiaS,
  Ex2, LaWo1, Ling and LaMu. A fresh check showed that this was wrong for five of them, and they were read on 10
  December. Exoo and Reynolds (ExRe, Discrete Mathematics 71, Elsevier open archive) give, in the proof of their
  Theorem 1 (p.122), a coloring of K16 for R(C4,K3,K3) = 17 by block matrices in two 5 x 5 circulants (p.119). The
  (C3,C3,C4) witness is now built from it, and the coloring that the search had found for that cell is kept in
  `phase3/search_XII_XIII/` as that search's result. Lazebnik and Woldar (LaWo1, Journal of Combinatorial Theory B 79,
  Elsevier open archive) define the graph (2.1) on F_q^2 (p.173), color its translates in Proposition 1 (p.174) and
  add one vertex in the proof of Theorem 1 (p.175), for q an odd prime power. The 3- and 5-color C4 witnesses are now
  their coloring. Lazebnik and Mubayi (LaMu, Advances in Applied Mathematics 28, Elsevier open archive) give, in
  Theorem 4 with r = 2 and t = 1 (p.547) and its proof (pp.547-549), a coloring for every prime power. The 4-color C4
  witness is their coloring; it is byte for byte the witness of the earlier runs. Ling (Ars Combinatoria 67, CC BY
  4.0) proves the same bound by relative difference sets (Theorem 3.4, pp.224-225); that construction is not used
  here. Tse (Tse3, JCMCC 62, CC BY 4.0) lists counts of colorings found by computer (Table II, p.191) and says that "The
  graphs themselves are available from the author" (p.189), so the (C4,C6,C6) cell keeps its search. No open copy of
  Schu (a 1992 thesis), BiaS or Ex2 was found. The preprint arXiv:2411.14364v1 (Taranchuk), read on 9 December for the
  form of the C4 rule, was withdrawn by its author on 23 Nov 2024 with the comment "Result has already been proven by
  Lazebnik and Mubayi"; it is no longer a source. The other cited works were looked for in a second sweep the same day (next entry).

- **10 and 11 Dec, cloud and browser, second sweep.** A further fresh check found that works marked "not looked for"
  are open and print colorings that rows use. So every work the survey cites for a VERIFIED row was looked for, with
  the exceptions named at the end. These are the works named on the VERIFIED rows' lines of Table XII (references
  column and general-results column, whose pointers to items of 6.3.1 were not followed) and of the table under item
  6.3.2.a, and, in items 6.3.2.b, d, e, f and l, the works for the lower bounds the rows use (LaWo1, Ling and LaMu;
  DzNS; SunYXL; SunYJLS; BoEr). Outside this scope are the rows marked SAME AS CLASSICAL CELL, whose witnesses are
  those of the classical cells (GG, KaSt and LayMa on the (C3,C3,C3) line; Chu1, Ex10 and FreSw on the Table XIII rows
  of C3), and the lines of the table under item 6.3.2.a for numbers that are not rows here (DyDz1, XuR2 and BoRa).
  Yang and Rowlinson (YR1, JCMCC 11, CC BY 4.0) list in Table 4 (p.216), for k = 2 with D2 = C5 (Fig. 1, p.220), the
  coloring of K16 with SC1 = 4K4, SC2 = 2K4,4 and SC3 = K8,8. Faudree, Schelten and Schiermeyer (FSS3, Discussiones
  Mathematicae Graph Theory 23) give in Example 1 (p.142) four cliques K_(l-1) in one color, the edges between the
  first two and between the last two in a second color and all other edges in a third, and note that l = 7 gives a
  coloring of K24 (p.143). The (C5,C5,C5) witness is now YR1's coloring and the (C7,C7,C7) witness FSS3's; before,
  they were the same graphs with the colors in another order. Bondy and Erdos (BoEr, Journal of Combinatorial Theory B
  14, Elsevier open archive) state in their section 4 (p.53) that for odd n the k-color number of Cn is at least
  2^(k-1)(n-1) + 1, as easy to see, without describing a construction; the doubling construction stays built here. Rao
  (an RIT master's thesis of 1997, open in RIT's repository with no license) prints on p.31 a coloring of K12 for
  (C5,C4,K3) found by computer search. It was transcribed here, its degree sequences equal those printed under it, and
  it passes both checkers and the controls (`check_subgraph_colormat.py --tables-XII-XIII`). It is cited on the
  (C3,C4,C5) row and not stored, since the thesis carries no license (registration, How each witness is obtained, rule
  4); the stored witness is the K4 blow-up built here. Lidicky and Pfender (LidP, arXiv:1704.03592v2) say of
  (C3,C5,C5) that "The lower bound is by Tse" (Theorem 6) and print no coloring for this cell. Wesley (We3,
  arXiv:2509.03784v1) proves the upper bounds for (C3,C6,C6) and (C5,C6,C6) by SAT and prints no coloring of K14. Sun
  and Yang (SunY, Journal of Beijing Jiaotong University 35, pp.14-17) say in their abstract (read at
  jdxb.bjtu.edu.cn) that Dzido et al. proved R3(C2k) >= 4k and that they prove R3(C8) = 16 by computer; the paper
  itself was not read. Radziszowski's chapter (Ra4, cited for the count of critical colorings of (C4,C4,C4)) was read
  in the author's preprint (cs.rit.edu/~spr/PUBL/paper61.pdf), which gives no such count and prints no coloring; the
  published chapter (Springer) was not looked for. Narvaez (Nar, an RIT master's thesis of 2015, open in RIT's
  repository with no license), cited on the (C5,C5,C5) line for the count of critical colorings, was read on 11 Dec
  from a copy downloaded elsewhere, since RIT refused the download here. It gives in Table 4.4 (p.20) 1 701 746 176
  (C5,C5,C5;16) colorings up to weak isomorphism, tallies them by the number of K4's per color in Table 4.5 (p.21),
  and draws three of them in Figure 4.6 (p.22) and the blow-up coloring with colors 4K4, 2K4,4 and K8,8, the same
  graphs as YR1's coloring, in Figure 4.1 (p.17). None of these drawings was used (the witness is YR1's coloring) or
  stored (the thesis carries no license), so no witness changes. No open copy was found of SunYWLX (Journal of Dalian
  University of Technology 46, index entries only), SunYXL (Graphs and Combinatorics 22, Springer), Sun (a 2006
  thesis) or Ex2 (Congressus Numerantium 59). YR2 (Utilitas Mathematica 44), SunYLZ1 (Utilitas 73) and SunYW (Utilitas
  76) are listed by title only, with no link to an article page or file, on Combinatorial Press's volume pages
  (combinatorialpress.com/um/vol44/, vol73/ and vol76/). Zhang, Sun and Wu (ZhaSW, Ars Combinatoria 111, pp.515-522,
  CC BY 4.0, open on Combinatorial Press) prove the upper bound R4(C6) <= 20 (Lemma 2.6, p.519), after citing the
  earlier bounds 18 <= R4(C6) <= 21 to SunYJLS and YR2 ([7, 10], p.516); their colorings (Figures 2 to 4, pp.520-522)
  are for four-color numbers with C4 and C6 mixed, which are on no row here. Not looked for are KoSS1 and KoSS2
  (Kohayakawa, Simonovits and Skokan) on the (C7,C7,C7) line and BenSk (Benevides and Skokan) on the (C8,C8,C8) line,
  which the survey cites for the formulas R3(C(2q+1)) = 8q + 1 and R3(C(2q)) = 4q for large q (the witnesses of those
  rows are built from FSS3 and DzNS); the published Ra4 chapter; and the works that items 6.3.2.a, b and l cite for
  bounds no row uses (Li4 in items a and l; Ir, Chu2, ChGra1, Boza8 and LiLin1 in item b; ErdG in item l). Boza8 was
  not looked for in this sweep; it was read for Table IVa (Lemma 9, p.4). Item d's bound (k + 1)m for odd k gives, for
  k = 3, the values of the (C6,C6,C6) and (C8,C8,C8) rows, 12 and 16; its work, DzNS, was read, and the (C8,C8,C8)
  witness is built from DzNS Theorem 2. The other items of 6.3.2 (c, g to k and m) give formulas and bounds no row
  uses and are outside the scope; Li4 and ErdG, cited in items k and h, are named above. On the R6(C4) row, the intake
  cell, whose witness on 36 vertices gives R6(C4) >= 37, above the survey's 34, neither of the row's two references
  was used. Ex22 (constructions said in the survey to be at Exoo's site) was not looked up, and Boza8
  (arXiv:2409.12770, the upper bound) was not read for this row; it was read for Table IVa (Lemma 9, p.4). Together
  with Schu, BiaS and the works read above, these lists name every work in the scope above and every reference on the
  R6(C4) row.

- **Sources as read**, with the SHA-256 of each file read here (none is fetched by the build). Survey DS1 rev. 18
  (https://doi.org/10.37236/21, the same file as in phase 2),
  9519a676ee381f02f03269c22e3f101162b2fdcc9d432e4103cb1192fdff91bc. Sun, Yang, Lin and Zheng,
  https://combinatorialpress.com/article/ars/Volume%20084/volume-84-paper-1.pdf,
  e505001c2a1f30071384ad989516996de473a9553e741653de80a9d4b30b2972. Sun, Yang, Jiang, Lin and Shi,
  https://combinatorialpress.com/article/ars/Volume%20084/volume-84-paper-28.pdf,
  60941ec9f9e6906d6f6db8247ad7efbc2c5126ef30904f238c59c156496d58f0. Dzido, Nowik and Szuca,
  https://www.combinatorics.org/ojs/index.php/eljc/article/download/v12i1n13/pdf,
  bbf1e0be30fd5dbd00a5e526e1fa70041569b688b678f7cdcbdc6f8d6ab69872. Exoo and Reynolds,
  https://doi.org/10.1016/0012-365X(88)90065-9, ce9aa6186ce05d8c478674c494f0e1839c91a583233923f3a06fd1b6fd249ef2.
  Lazebnik and Woldar, https://doi.org/10.1006/jctb.2000.1954,
  ca7518c82f20dca28612a924a589e96d48731110970fbd061a0f3fcc6d6dc75a. Lazebnik and Mubayi,
  https://doi.org/10.1006/aama.2001.0794, 795623aafb64465320febe74f8a5abe50381fb7d7a3fab36d528452491a20845. Ling,
  https://combinatorialpress.com/ars-articles/volume-067-ars-articles/some-applications-of-combinatorial-designs-to-extremal-graph-theory/,
  b411ceff90d3522b67acba1b5b6cd8db71eba8fabcc47bfaca2cceb284316811. Tse,
  https://combinatorialpress.com/jcmcc-articles/volume-062/a-note-on-some-ramsey-numbers-rc_p-c_q-c_r/,
  59d439891a04c1b7953d59e56458b8741abdc9672fc935ce6f2f9606fa8a1340. Yang and Rowlinson,
  https://combinatorialpress.com/article/jcmcc/Volume%2011/vol-11-paper%2021.pdf,
  3ed40a927c58356104e97e5c934b595a54edba2f206e6a8ee60501a1796d2ad1. Faudree, Schelten and Schiermeyer,
  https://www.dmgt.uz.zgora.pl/publish/pdf.php?doi=1191,
  aeca3efeb8341cd4410db18eb27979b73bcd08c450656794d2ebc5275ca55a57 (the site makes the PDF at each download and writes
  that time into it, so a new download has another SHA-256; on 12 Dec two downloads differed in SHA-256 and had the
  same size and the same text as the file read here). Bondy and Erdos,
  https://doi.org/10.1016/S0095-8956(73)80005-X, 5ea3255355e7cfa7a17380cd6e1f7a0058b23fd1f4db5edf4dabecd57b4d2180.
  Rao, https://repository.rit.edu/theses/654, 57d53c6ff0b326eed24741421794a219ab96a2f2bc0d1be6a5590a5555c71a6f; the
  transcription of its p.31 coloring (colors put in the order C3, C4, C5) has SHA-256
  31257dc74086dfdae13a413f2f71e1dd997c57717223ec88a62fe9940e0586a9. Zhang, Sun and Wu,
  https://combinatorialpress.com/article/ars/Volume%20111/volume-111-paper-43.pdf,
  91ee4c144bcf529248e650bcae6402b2115978dc8b447c3cb471f0e0c34e8624. Lidicky and Pfender, https://arxiv.org/pdf/1704.03592v2,
  96ea9bc08fa287e3ab859468152a9bed47effd39d368ab6272ab0c65e819c5be. Wesley, https://arxiv.org/pdf/2509.03784v1,
  4b8e6947850feedd0a690eadedb7ffe9105bfb979648372af6ea023e2abc3ad3. Radziszowski (preprint of Ra4),
  https://www.cs.rit.edu/~spr/PUBL/paper61.pdf, 29b8dd5ee4a1c85b856ab10e69fe96eeec7648cd86418b4a1551620bf8747d5d. Sun and
  Yang, the abstract at https://jdxb.bjtu.edu.cn/CN/Y2011/V35/I2/14 (a web page, no file). Narvaez, https://repository.rit.edu/theses/8665,
  c03e80589d1e3e22b160525d68f60d295345ba305eff4c26a5ac278565479007. Taranchuk, https://arxiv.org/pdf/2411.14364v1
  (withdrawn), b768559235bf7561462579304999efe11f63d790c17793feb9e8f973bd634b22.

- **9 Dec, cloud.** Three cells were taken to have neither a construction nor a file that could be read here, namely
  (C3,C3,C4) [ExRe], (C3,C4,C4) [Schu] and (C4,C6,C6) [Tse3]. A SAT
  search found each coloring in under half a second (`phase3/search_XII_XIII/`). Since 10 December the (C3,C3,C4)
  witness is ExRe's construction (above), and the searches stand for the other two cells.

## The checks (registration, Amendment 5)

- **9 Dec, cloud, trial checks.** With the default route, networkx's VF2 had no answer after 160 s for C7 in one color of
  the 48-vertex witness for R4(C7), while `subg.c` took 2.5 s. For the 96-vertex witness for R5(C7), `subg.c` had no
  answer after 170 s for C7 in its top color (one K48,48), while the SAT encoding answered in 0.07 s.
  Amendment 5 followed. `bipartite.c` and `bipartite.py` were written, with
  `test_bipartite.py`, which passed on every graph on 1 to 8 vertices in the cloud before any witness was checked. With
  `--tables-XII-XIII`, all 46 witnesses passed in the cloud, with every check and control. None of these trial records
  is published.
- **9 Dec 11:27, Mac, run 1.** The run stopped at its first step, before any test, because the repository bundle sent to
  the Mac held only the new commits. A bundle with the full history was made and tested by cloning that file itself.
- **9 Dec 11:31:17 to 11:49:27, Mac, run 2** (`phase3/run_XII_XIII_mac.sh 12`). The full checker test passed, then all
  46 witnesses passed. Its records are not published. A fresh check of the prepared release then found faults in the
  text of the build script (a lemma named wrongly for R(C6,C6,C6), a source's statement applied beyond its stated range
  without saying so, and a reference to a file that does not exist), so the script was corrected and the run repeated.
  The witnesses did not change.
- **9 Dec 12:37:50 to 12:55:53, Mac, run 3** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46
  witnesses passed again. Its records are not published. A second fresh check found that the text of the build script
  still credited the C4 colorings for 3 and 5 colors wrongly (the coloring Taranchuk refers to is Lazebnik and Woldar's)
  and had colons in the middle of sentences in its comments, so the script was corrected and the run repeated. The
  witnesses did not change.
- **9 Dec 19:08:38 to 19:26:41, Mac, run 4** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46
  witnesses passed again. Its records are not published. A third fresh check of the prepared release found that the
  build script quoted Taranchuk's paper inexactly and said the paper describes Lazebnik and Woldar's coloring, where it
  refers to it and gives its extension to q a power of 2, and that a docstring and a comment still had colons in the
  middle of a sentence. It also found faults in the documents only (a second copy of the checker-test output, a wrong pointer to the
  argument for the C4 colorings, and a sentence naming the wrong checkers for colors that avoid C3). The script and
  `test_bipartite.py` were corrected and the run repeated. The witnesses did not change.
- **9 Dec 20:03:11 to 20:21:15, Mac, run 5** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46
  witnesses passed again. Its records are not published. A fourth fresh check found that arXiv:2411.14364, where the
  form of the C4 rule was read, had been withdrawn by its author on 23 Nov 2024, and that the texts credited it with an
  extension the survey credits to Ling and to Lazebnik and Mubayi. It also found that two documents disagreed on
  whether the cited papers were read, and that one trial was described as a search that "did not finish". The build
  script and the documents were corrected and the run repeated. The witnesses did not change.
- **9 Dec 20:57:59 to 21:16:05, Mac, run 6** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46
  witnesses passed again. Its records are not published. Later fresh checks found faults in the documents only, and
  then that two page ranges in the build script were short (the proof of SunYJLS Lemma 2 ends on p.341, and the proof
  of DzNS Theorem 2 on p.4). The script was corrected and the run repeated. The witnesses did not change.
- **9 Dec 22:17:03 to 22:35:46, Mac, run 7** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46 witnesses
  passed again. Its records are not published. A fresh check then found that cited works these texts called unreadable
  are open. They were read (above), and the build script was changed to build the (C3,C3,C4) witness from ExRe and the
  3- and 5-color C4 witnesses from LaWo1.
- **10 Dec 14:23:38 to 14:42:09, Mac, run 8** (`phase3/run_XII_XIII_mac.sh 12`). The checker test and all 46 witnesses
  passed. Three witnesses changed from run 7, as intended, (C3,C3,C4) on 16 vertices, (C4,C4,C4) on 10 and five-color
  C4 on 26. Its records are not published. A fresh check then found that cited works on other rows are open and print
  colorings that rows use; they were read (second sweep, above), and the build script was changed to build the
  (C5,C5,C5) and (C7,C7,C7) witnesses as YR1 and FSS3 print them.
- **10 Dec 16:22:24 to 17:02:17, Mac, run 9** (`phase3/run_XII_XIII_mac.sh 12`). The full checker test ran first
  from 16:22:24 to 16:58:08, with 0 disagreements in every test, including
  `test_bipartite.py`. Then every witness was built and checked from 16:58:08 to 17:02:17. All 46 passed. Every color
  had no copy by its two checkers, every planted copy was found, and every one-vertex-larger control found a copy. Two
  witnesses changed from run 8, as intended, (C5,C5,C5) on 16 vertices and (C7,C7,C7) on 24, which are the same graphs
  as before with the colors in the papers' order; the other 44 are byte for byte those of run 8. All 46 equal the
  cloud build of 10 December. Its records are not published. A fresh check then found two code comments that misstate
  what the code does, one in `check_subgraph_colormat.py` (the bipartiteness tests replace both `subg.c` and
  `sat_sub.py`, not only `subg.c`) and one in the docstring of `boer()` in `build_XII_XIII.py` (the i-th doubling is in
  color i + 1). They were corrected and the run was repeated.
- **11 Dec 17:30:58 to 18:00:38, Mac, run 10** (`phase3/run_XII_XIII_mac.sh 12`, commit with the two comments
  corrected). The full checker test ran first, from 17:30:58 to 17:58:05, with 0
  disagreements in every test, including `test_bipartite.py`. Then every witness was built and checked from 17:58:05 to
  18:00:38. All 46 passed. The 46 witnesses are byte for byte those of run 9. Its records are not published. A fresh
  check then found a docstring that misstates the paper, in `sunyjls()` of `build_XII_XIII.py`, which called L_1 one of
  the mutually orthogonal Latin squares; SunYJLS take L_2, ..., L_r as those squares and define L_1 with every row
  1, ..., r (p.336). It was corrected and the run was repeated.
- **12 Dec 14:33:43 to 14:52:54, Mac, run 11** (`phase3/run_XII_XIII_mac.sh 12`, commit with the docstring corrected).
  The full checker test ran first (`phase3/checker_tests_XII_XIII/`, from 14:33:43 to 14:50:58), with 0 disagreements
  in every test, including `test_bipartite.py`. Then every witness was built and checked from 14:50:58 to 14:52:54. All
  46 passed. Every color had no copy by its two checkers, every planted copy was found, and every one-vertex-larger
  control found a copy. The 46 witnesses are byte for byte those of runs 9 and 10. The check records are in
  `intake/checks/2026-12-09_phase3_<id>/`.

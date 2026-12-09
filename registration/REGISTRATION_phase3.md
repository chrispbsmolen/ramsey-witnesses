# Registration: Ramsey phase 3, witnesses for the survey's other two-color and cycle tables (approved 5 Dec 2026)

Drafted 5 Dec 2026 [edited] before any computation. [edited] Approved by Christopher
5 Dec 2026 18:39 (approval line below).

## Why
Christopher Smolen decided on 5 Dec 2026 (18:15 to 18:23) to extend the repository to the survey's other two-color and
cycle tables, in stages. [edited] The checked witnesses are meant to help with the survey's next revision. [edited]

## Problem, at source
Radziszowski, Small Ramsey Numbers, DS1 revision 18 (24 April 2026), PDF SHA-256 9519a676...91bc. Its Tables IIIa to XIII
(outside XIa and XIb, already covered) list 789 entries: 614 exact values, 134 bounds, 41 formulas; 703 have a lower side,
and every lower side rests on a coloring that avoids the two graphs. Transcribed cell by cell from the page images on
5 Dec 2026 (`phase3/cells_DS1rev18_tables_III_XIII.csv`). [edited]

## Scope
IN: the 703 entries with a lower side in Tables IIIa, IIIb, IVa, IVb, IVc, Va, Vb, VI, VII, VIII, IXa, IXb, X, XII, XIII,
and single numeric lower bounds in the text of sections 3 to 6 outside 6.1 and 6.2 (listed in a step-0 inventory before
any build; for example 5.13, R(P,P) for the Petersen graph). Newer bounds above the survey's for these entries are
entered by the existing intake rule (registration/REGISTRATION_intake.md).
OUT, for this phase: the cumulative data of section 8 (phase 4); hypergraphs, section 7 (phase 5); upper bounds; any
claim that a survey entry is wrong; general formulas as such (a formula entry is covered through its instances only
where the table prints a number).

## How each witness is obtained (decided 5 Dec 18:35) [edited]
1. Where the cited paper gives a construction (a formula, distances of a circulant, a standard graph family, a product
   or gluing rule), the witness is built here from the paper's text, each step cited to page.
2. Where the coloring was found by computer search and only the author's own file shows it, the author's published file
   is used, checked here, and credited to the author with its address and SHA-256.
3. No search is run here only to avoid using such a file. A search here is for entries with neither a construction nor
   a published file, and only after that list is known (step 0) and Christopher has agreed to it.
4. Storage: stored when its license allows (with the license notice) or the author has given written permission;
   otherwise listed with its address and SHA-256 and not stored.
5. Credit on every row: the people who proved the bound (the survey's reference for the entry); the file to whoever
   made the file ("built here" for ours, with the construction credited).

## The six entries whose labels needed a decision (assessed 5 Dec 2026 from the survey's text) [edited]
1. Table Vb, R(C9,K9) = 65 "conj." and the formula cells marked "conj." (K8 to K12): the value is conjectured (4.2: "Open
   conjectured cases are marked in Table Vb by 'conj.'"); its lower bound is proven by 5.18.a, R(G,H) >= (chi(G) - 1)(c(H) - 1)
   + 1 [ChH2]: here 65, witness on 64 vertices (8 disjoint K8 against their complement). Row: CONJECTURE for the value, with
   a separate lower-bound row R >= 65 [ChH2]. Formula cells: not cells, noted "conjectured formula; lower bound by 5.18.a".
2. Table XIII single top numbers: lower bounds. m = 5, 7 by 6.3.2.a ("The lower bounds for m = 5, 7 are implied by
   6.3.2.l") and 6.3.2.l [BoEr]; m = 8 by 6.3.2.e [SunYXL] and 6.3.2.f [SunYJLS] (R4(C8) >= 20, R5(C8) >= 28). Seven lower-
   bound rows.
3. Table VII, Bn row, C4 column: an estimate (4.4.c "likely R(C4,Bn) = n + O(sqrt n)"), not a number. Not a cell.
4. Table XII "values for k=8, 9, 10 are 12, 13, 13 [Sun2+]": exact values R(C4,C4,C8) = 12, R(C4,C4,C9) = 13,
   R(C4,C4,C10) = 13 (6.3.1.f, [SunYLZ2]). Three rows.
5. Table IIIa R(K6, K4-e) = 21: proven in [ShWR] (3.1.j, 8.1.i); [McN] was an unpublished prior claim. Row credits [ShWR],
   with McNamara's earlier claim noted.
6. Reference slots printed "..." (Vb, VI, VII): the survey defines no meaning; each value lies in the range of the row's
   general theorem (for example 4.4.h [FRS9] for B2/C7, B3/C9, B4/C11). Rows credit that theorem. W5/C8 and W6/C8 rest on
   the formula column's reference only (SuBB2): to be confirmed against the paper in step 0.
The transcription (`phase3/cells_DS1rev18_tables_III_XIII.csv`) [edited] is kept as transcribed; these labels are applied in
the step-0 inventory, which records each change against the transcription.

## Evidence tiers
VERIFIED (checked here as below), PARTIAL (some colors checked, the rest by a cited theorem; not counted), CITED (bound in
the survey, no file found or not checkable here), DISPUTED (a file that fails the check, or a construction that does not
give the claimed coloring when built from the text; recorded as "not reproduced from the text", never as an error in
the survey). The survey's "conj." entries in Table Vb are CONJECTURE: recorded, not counted as proven values.

## Verification protocol
- A new checker for "no copy of G in color 1 and no copy of H in color 2" (and for three colors in Table XII), two
  independent exact programs, each with its own file reader: (a) a backtracking subgraph search written here in C;
  (b) a second method of a different kind (a SAT encoding solved by an off-the-shelf solver, or networkx's VF2 matcher
  for small orders). Both must report "no copy" in every color.
- Controls in every color: the checkers find a copy of G or H planted in the coloring, and find one in a coloring one
  vertex larger built by adding a vertex joined in the forbidden pattern where the theory says one must exist.
- Before any witness is checked: both programs run on all graphs up to 8 vertices against a brute-force count, and on
  known cases from the survey's cumulative data; any disagreement stops the phase (kill criterion 1).
- Clique checks (the existing checkers) stay for entries where both graphs are complete or complete minus an edge.
- Reductions only as phase-2 Amendments 1, 5 and 10 allow (verified automorphisms).
- Each run logged in VERIFICATION_LOG.md; each witness has a check record in intake/checks/<id>/ with SHA-256 values.

## Order
Step 0: inventory of the text bounds; for each of the 703 entries, how its witness is obtained (construction, author's
file with license, or neither). Then build and check in this order: Va and Vb (paths and cycles, mostly standard
constructions), IIIa and IIIb, the IV tables, VI to X, then XII and XIII. Each group goes public as its own gated push.
Pull-request intake with an automatic check (as in ca-tools) is designed in this phase, registered separately before it
is switched on.

## Compute
Building and small checks in the cloud. Any check longer than about 10 minutes goes to Christopher Smolen's own
computer, after its start check says the job fits [edited], with measured peak memory and cores, and Christopher's OK
for each job.

## Kill criteria
1. The two checkers disagree with each other or with brute force on any test graph: stop, fix the cause, rerun all tests.
2. A built coloring fails the property its paper claims: recheck the construction against the paper twice; if it still
   fails, DISPUTED "not reproduced from the text", and nothing else from that construction is entered until understood.
3. A check that would take more than about a day of Mac time at 4 cores: PARTIAL, not attempted further in this phase.
4. A transcription error found in cells.csv: the whole table it belongs to is re-read from the page images before use.

## No maintenance obligation
As for the earlier phases: a dated snapshot, maintained under registration/REGISTRATION_intake.md for as long as
Christopher chooses.

## Approval
Approved by Christopher Smolen, 5 Dec 2026 18:39 Chicago. [edited]

## Amendment 1 (6 Dec 2026)
Decided by Christopher Smolen, 6 Dec 2026 12:39 [edited]. The usage monitor [edited] and the start check [edited] are
retired. A Mac job is handed to Christopher as one Terminal command with cores, expected memory and time, and runs only
when he starts it. The rule that every Mac job needs his OK is unchanged. [edited]

## Amendment 2 (7 Dec 2026)
Approved by Christopher Smolen, 7 Dec 2026 00:23 Chicago: the amendment is the first sentence below, the text he
approved; the reason after it was recorded with it. [edited]
In a color whose forbidden graph is complete, the no-copy check and its controls use the two existing exact clique checkers (clique.c and gen0) in place of subg.c and VF2; the
other color still uses subg.c and VF2. [edited] Reason: a general subgraph search for a complete graph in a dense color does not
finish in practice (6 Dec, one K11 color on 39 vertices: subg.c stopped after 2 minutes and VF2 after 5 minutes without
an answer), while clique.c and gen0 are exact, independent, each with its own reader, and already check every classical
cell. This applies to the 42 Table Vb rows checked so far, whose complete-graph colors were checked this way. [edited]

## Amendment 3 (7 Dec 2026)
Approved by Christopher Smolen, 7 Dec 2026 20:57 Chicago; the proposal he approved is removed, and the paragraph below,
which states it, was recorded with his approval. [edited]
[edited] In a color whose forbidden graph is a complete bipartite graph K_s,t (stars K1,t included), the no-copy check and
its controls use kst.c (C) and kst_count.py (Python), each with its own reader of the color matrix, in place of subg.c
and VF2; C4 stays with subg.c and VF2. Both programs are tested against brute force on every graph up to 8 vertices
(test_kst.py, run by run_mac.sh) before any witness is checked. [edited]
Note, 8 Dec 2026: C4 is also printed in Tables IVb and IVc under the name K2,2. The checker chose its programs by the
name, so in the Mac run of 8 Dec 10:20 those 20 colors went to kst.c and kst_count.py. Fresh check CHECK1 (14:05)
found this. The checker now sends K2,2 to subg.c and VF2 like C4, as the amendment says; the published records are from
the run of 14:11 that followed. This applies the amendment and does not change it. [edited]

## Amendment 4 (8 Dec 2026)
Approved by Christopher Smolen, 8 Dec 2026 16:09 Chicago; the proposal he approved is removed, and the paragraph below,
which states it, was recorded with his approval. [edited]
[edited] In Tables VI to X, a color whose forbidden graph is a wheel, a fan or a cycle is checked by subg.c and by a SAT
encoding of subgraph search solved by CaDiCaL (python-sat), in place of VF2; a color whose forbidden graph is a book B_n
with n >= 2 is checked by two counting programs, one in C and one in Python, each with its own reader of the color
matrix; B1 = K3 stays with clique.c and gen0. The SAT check and the book programs are tested against brute force on
every graph up to 8 vertices before any witness is checked. [edited]
Note, 8 Dec 2026 16:09: names in these tables also cover complete graphs (W4 = K4, F1 = K3, B1 = K3, and W3 = K3 where
printed); as for B1, any forbidden graph that is complete stays with clique.c and gen0 (Amendment 2), whatever its name.
A book is recognized by its edges, so B2 = K4 - e goes to the book programs. This applies the amendment and does not
change it. [edited]

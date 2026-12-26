# The current table: files and columns

`table/make_register.py` writes `register.csv`, `cells.csv`, `claims.csv` and `CURRENT.md`, and
`table/check_register.py` checks them. Their inputs are the closed records of phase 1 and phase 2, pinned by SHA-256 in
`closed_inputs.csv`, and one open file, `intake.csv`.
The intake holds the items in flight at phase 2's close and everything received or found since, each in its own row. The third-party files and claims that phase 2 recorded only in its notes, search records or
check logs stay there, and each is entered when its file has been fetched at a fixed address and checked here.
The rules are in `registration/REGISTRATION_intake.md`. The closed records are never rewritten. Their own labels are kept in the
columns `status_4_nov`, `label_phase2` and `label_in_phase`, with the meaning their registration gives them.

## register.csv: one row per file (claims with no file are in claims.csv)

| column | meaning |
|---|---|
| witness_id | `p1:` phase-1 ledger id, `p2:` phase-2 file name, `in:` intake id |
| cell | the Ramsey number's parameters, sorted. These are clique orders, or, for a cell outside the classical table, the names of the forbidden graphs (`registration/REGISTRATION_intake.md`, Amendment 1). For example C4,C4,C4,C4,C4,C4 is R_6(C4) |
| colors | number of colors |
| n | vertices of the file, as recorded (blank where no record gives it) |
| n_measured_here | vertices counted from the stored file by `make_register.py`, for phase-2 and intake rows. Blank for phase-1 rows, whose n was measured by the phase-1 run (`results/ledger.csv`), and for linked files |
| bound_from_witness | n + 1, the lower bound the file gives if it is a witness. Only rows whose `checks` is a passing value and whose `decision` is accepted count as witnesses |
| claimed_bound | the bound its source claims (intake rows) |
| origin | third party: public file, third party: sent by the author, third party: printed, transcribed here, built here from a published construction, or found here by search |
| file_credit | who made or published the file |
| public_date | the earliest dated public posting of the file (repository commit, Zenodo record, paper version), where recorded |
| construction_credit | the graphs or colorings the file was built from, and their authors |
| ai_tools_used | Yes where the credited authors say that they used AI tools in the work that found the result, No where they say they did not, Unclear where they say they used AI tools but not whether for that work, blank where they do not say so. A file built here from a published construction, or typed in from a printed paper, has the answer of the published work. The four files found here by search say Yes. From `table/ai_tools.csv`, which gives for each answer the rows it covers (witness_ids separated by semicolons, a final * marking the start of an id), where the authors say it and for what, its address, the page's date and the date it was read. For files submitted from 19 December 2026 on, the answer is the submitter's, from the issue template |
| bound_credit | the survey's reference for the cell's value (revision 18), which may be a paper or a personal communication |
| survey_basis | for witnesses, compared with the survey's table only: in the survey table (the bound is at most the table's value), implied by the survey's own items (above the table, but given by items and entries of the survey itself), or above the survey table; not in the survey for a bound whose graphs and colors the survey states no lower bound for (registration/REGISTRATION_intake.md, Amendment 4). Blank for rows that are not witnesses, and for witnesses of cells with no survey value entered before Amendment 4 |
| license | the license found for the file |
| held | stored here, or linked at its fixed address |
| file, url, sha256 | where the file is and its SHA-256 |
| canonical_hash | SHA-256 of a canonical form of the graph (pynauty certificate), so that two files of the same graph are recognized. For a coloring with more than two colors, the certificate of the layered graph that `intake/check_colormat.py` describes (colors kept as numbered). Computed for intake rows |
| checks | two checkers, every color; two checkers, symmetry-reduced; two checkers and a cited theorem; one checker, every color; one checker, some colors; not completed; not checked; failed |
| check_scope | what was checked, in the words of the record |
| check_date | the date of the check run here, where recorded |
| check_record | where the logs are |
| label_in_phase | the label the phase record gives, unchanged |
| registration | the registration the row was checked under |
| entered_on | for phase rows, the date the row's record entered the repository (4 November 2026 for phase 1, the commit that added the file for phase 2). For intake rows, the date of the decision, or of receipt while the decision is pending |
| decision | accepted, pending, failed or withdrawn (intake rows), accepted for phase rows that are witnesses |
| record_of | the input the row comes from |
| notes | as in the record |

A file credit can be shown differently from the name in a closed record, without changing that record:
`table/credits_shown.csv` gives the source, the credit shown and its entry in `CORRECTIONS.md`.

## cells.csv: one row per cell

`status_4_nov` and `label_phase2` are copied from the closed records. `status_now` says whether the survey's value has
a witness checked here, and by how many checkers. `best_*` describe the witness giving the largest bound, `best_ai_tools_used` included. `same_bound`
lists other witnesses giving that bound. `received_not_counted` lists intake rows that are not accepted witnesses, and
`claims` the claims recorded for the cell.

## claims.csv

Claims of a bound with no file checked here, with who made them, where, and why they were not checked.

## table/papers.csv

The paper shown beside a witness file on the web page, where the file's authors asked for it (for the certificates of
Coniglio et al., 22 December 2026). One row per paper.

| column | meaning |
|---|---|
| witness_ids | the rows of `table/register.csv` it covers, separated by semicolons, a final * marking the start of an id |
| reference | the paper, with its authors' names as they asked for them |
| url | the paper's page |
| page_date | the date of the version cited |
| read_on | the date the page was read here |

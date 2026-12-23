# Registration: intake of witnesses

Written 21 and 22 November 2026, after phase 2 closed at commit c220722 (phase-2 Amendment 11). The intake holds the items in flight at phase 2's close and everything received or found since, each in its own row. The third-party files and claims that phase 2 recorded only in its notes, search records or check logs stay
there, and each is entered when its file has been fetched at a fixed address and checked here. Three GitHub issues (#1
received 18 November, #2 and #3 received 20 November) had already been received when this was written, and they are
decided under it like any later item.

## Scope

In:
- a witness file for a lower bound on a Ramsey number, for a cell of the survey's tables or a cell the survey leaves
  blank, that is public at a fixed address (a repository commit, a DOI version, or an archived copy), or that its
  author sent with written permission to publish it here
- a claim of a lower bound with no file checked here, recorded as a claim and never as a witness

Out: any claim that a survey entry is wrong, and upper bounds.

## How a witness is checked

- Two independent exact checkers, `clique.c` of this repository and `phase2/scripts_as_run/build_round2/checker/gen0.c`,
  each reading the file with its own reader, on every color of the whole object. A reduction may be used only as
  phase-2 Amendments 1, 5 and 10 allow, and the row says which.
- Controls: each checker must find a clique one smaller than the forbidden size in every color where one exists, and
  must find the forbidden clique in a copy where one was planted.
- `verify_ramsey.py` is also run.
- The logs and the scripts as run are stored with SHA-256 under `intake/checks/<id>/`.
- A TIMEOUT is never a check.

## Decisions

Each received or found item gets one row in `table/intake.csv` with one of these decisions:

| decision | meaning |
|---|---|
| pending | recorded, and not yet checked under this registration (a row says what, if anything, phase 2 checked) |
| accepted | checked here as above, and every check passed |
| failed | a check here did not pass. The logs are kept and the file is never listed as a witness |
| noted | a claim with no file checked here, entered only when its source has been read again, and listed only in `table/claims.csv` |
| withdrawn | removed from the current tree at the request of its author or holder (CORRECTIONS.md). Git history keeps it |

Every decision that makes a file count or stop counting (accepted, failed, withdrawn) is its own commit, so every
change in the list of witnesses belongs to one decision. Rows recorded as pending or noted may share a commit. A row is
never deleted. If a later recheck fails, the decision becomes failed with its date and logs.

## What each row records

- the file credit (who made and published the file) and, where it is known, its public date, the earliest dated public
  posting
- the bound credit (the survey's reference for the value, if the survey has one), kept separate from the file credit
- the construction credit, when the file was built from other graphs
- the survey basis, compared with the survey's table only: in the survey table, implied by the survey's own items, or
  above the survey table
- for each accepted witness, a canonical-form hash of the graph or coloring, so that two files of the same object are
  recognized. When two files give the same bound, both are listed, earliest public date first
- the date of the check here, and exactly what was checked

## Files and licenses

A file is stored here when its license allows redistribution, with the notices the license requires. For CC BY 4.0
(section 3(a)) these are the creator, the copyright notice, a notice that refers to the license, a notice that refers
to its disclaimer of warranties, the source link, and a note if the file was modified. For MIT they are the copyright
and permission notice. Otherwise the row links the file at its fixed address with its SHA-256. A file sent by its author is stored only with the author's written permission.

## Survey revisions

The survey reference is revision 18 (24 April 2026). When a new revision appears, its values are read into a new
dated snapshot beside the old one, which is kept. The current view says which revision it compares against.

## Maintenance

This replaces the line "No maintenance obligation" of the phase-1 registration. The repository is maintained by
Christopher Smolen. Each change to the current view is released under a git tag. If maintenance stops, the last
tagged release stays as the dated snapshot.

## Amendment 1 (9 Dec 2026)
Adopted 9 Dec 2026, before any witness under it was checked on the Mac (a trial
run in a workspace came first).
A witness for a cell whose forbidden graphs are not all complete is checked the way phase 3 checks it
(`registration/REGISTRATION_phase3.md`, "Verification protocol", with its Amendments 2 to 4). Two independent exact
checkers run on every color, and every color gets a planted copy and a one-vertex-larger control. `verify_ramsey.py`
checks cliques only and is not run on those colors. Everything else in this registration is unchanged.

## Amendment 2 (19 Dec 2026)
Written 19 Dec 2026 by Christopher Smolen, after the checks it covers had been run. It was not adopted before them.

A witness may be accepted when one exact checker, `clique.c` of this repository, has checked every color of it. Its
row says "one checker, every color", and the table labels it One checker, as it labels the phase-1 witnesses checked
the same way. For such a witness:
- `clique.c` runs on every color of the whole object, or on pieces that together cover it exactly. A symmetry used
  to make the pieces is verified on the file itself, and the row and the scripts as run say how the pieces were made.
- The controls of this registration are run with `clique.c`.
- The logs, the scripts as run and the SHA-256 of every input are stored under `intake/checks/`, in the
  witness's own folder or in a run folder that its `CHECKS.md` names.
- `gen0.c` is not run. Nor is `verify_ramsey.py`, which calls `clique.c` and would repeat the same search.

If a second checker is later run on such a witness and passes, its row becomes two checkers in a commit of its own.
Witnesses checked by both programs keep their label. Everything else in this registration is unchanged.

The first witnesses under this amendment are the certificates for R(3,39) to R(3,43) of Coniglio, Furini, Ljubic,
San Segundo, Thuerauf and Traversi (arXiv:2608.18769). Their check by `clique.c` took about 990 hours, the elapsed
times of the pieces it was split into added up.

## Amendment 3 (19 Dec 2026)
Written 19 December 2026 by Christopher Smolen.

Each witness row says whether the credited authors used AI tools in the work that found the result: Yes, or No, where
they say so, Unclear where they say they used AI tools but not whether for that work, and blank where they do not say
so. A file built here from a published construction, or typed in from a printed paper, has the answer of the published
work. For a file submitted with the issue template "Submit a lower bound", the answer is the submitter's.
`table/ai_tools.csv` records each answer, the rows it covers and where it was given. The answer does not change how a
file is checked or whether it is accepted.

## Amendment 4 (22 Dec 2026)
Written 22 December 2026 by Christopher Smolen, before any witness under it was checked. The same day, after the first
witness was checked and before anything was entered under it, its wording was corrected on his approval four times:
what counts as given by the survey ("gives no number", then "gives no lower bound", then "lists no lower bound", then
"states no lower bound for those graphs and colors"), and the rule on lower bounds that follow from the survey's
entries (added, then narrowed to the largest, then made to cover general formulas as well).

The scope widens to lower bounds the survey does not state. In, besides the items of "Scope": a witness file for a
lower bound on a Ramsey number of fixed graphs and a fixed number of colors for which the survey states no lower bound
for those graphs and colors, in neither a cell of its tables nor a value in its text, public or sent under the same
conditions as the first item of "Scope". A general formula of the survey, and a lower bound that only follows from its
other entries, do not count as stating one.

For such a witness:
- It is checked as this registration and its Amendment 1 say: two independent exact checkers on every color, with
  the same controls, and the same records under `intake/checks/`.
- Its row in `table/intake.csv` has the survey basis "not in the survey". Its notes give the largest lower bound for
  the number that the survey's entries yield (by putting the graphs and colors into a general formula, from fewer
  colors, or from a subgraph), with the entry it comes from, and credit that entry's authors as earlier work. The
  table shows it with no survey value.
- The file credit, the public date, the license and the answer of Amendment 3 are recorded as for any other row.

Upper bounds, and any claim that a survey entry is wrong, stay out. Everything else in this registration is unchanged.

A cell of named graphs with a comma in a name, such as K2,3, is written in `table/intake.csv` and the tables with x for
that comma (K2x3, as the phase-3 file names do), and shown with the comma.

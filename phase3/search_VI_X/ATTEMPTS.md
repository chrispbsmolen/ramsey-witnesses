# Searches for Tables VI to X: what was tried (8 December 2026)

Approved by Christopher Smolen on 8 Dec 2026 (pickers): the 26 entries with neither a construction nor a file
(15:56 CST, "Yes, search them (Recommended)"), then VII B10/C4 and IXa B4/B9 ("Yes, search both (Recommended)").
All runs in the cloud workspace with python-sat 1.9.dev26 (CaDiCaL 1.5.3).

1. `circ_search.py` on all 26 entries (`logs/circ_search_first_pass.txt`): circulant colorings found for VIII W4/W5,
   W5/W5, W5/W6 and W6/W6; none exists for the other 22 (the search is exhaustive over circulant colorings).
2. `sat_search.py` without options found the other 19 book and cycle entries and VI W5/C4 in seconds each.
3. VI W9/C4 and W9/C6: found with `--lazy-wheels`.
4. IXa B5/B9 on 27 vertices and IXa B4/B9 on 26 vertices: the search over all colorings had not finished after
   about 30 and 4 minutes and was stopped; with `--blocks=3` and `--blocks=2` a coloring was found in seconds.
5. VIII W4/W6 on 18 vertices: the search over all colorings with `--lazy-wheels` had not finished after about 10
   minutes and was stopped; with `--blocks=2` and `--blocks=3` there is none (NONE); `--blocks=6` had not finished
   after 280 seconds; `--blocks=9` found one.
6. The first runs passed a time limit in seconds, which had no effect (CaDiCaL in python-sat cannot be interrupted;
   the timer raised an error in its own thread when it fired). The option was removed, and every coloring stored in
   `found/` was then made again by `run_searches.sh` with the program as it is now (`logs/`).

# Web page

The repository's web page is the folder `docs/`. With GitHub Pages set to publish the `docs` folder of the `main` branch, it is served at https://chrispbsmolen.github.io/ramsey-witnesses.

## Files

- `docs/index.html` and `docs/common.js`: the page.
- `docs/data.json`: every row of the table, written by `site/make_data.py` from `table/cells.csv`, `table/register.csv`, `results/coverage.csv` and the `phase3/coverage*.csv` files. Where a cell is shown follows the column `survey_tables` of `results/coverage.csv` (or of `table/cells.csv` when the first has no row for the cell). A cell listed as IIa/Ia is shown under Table IIa and Table Ia. A cell with any other label naming two tables is shown under the first table named. A cell with no label that a table of the survey prints with an upper bound only is shown under that table (`site/upper_only.py`: R(6,14) under Table Ia, R(K10,K5-e) under Table IIIa). A cell with no label that no table of the survey prints is shown under the tab No table (group Other). `table/cells.csv` keeps only the table that gives the survey lower bound, so R(4,15), which the survey prints in both Table IIa and Table Ia, is IIa/Ia only in `results/coverage.csv`.
- `docs/history.json`: every tagged edition (tags `table-*`), what changed in each compared with the one before, and each row's history, written by `site/make_history.py` from git.
- `docs/.nojekyll`: the files are published as they are, with no Jekyll build.

## Rebuilding for a new edition

After a new edition is tagged, run from the repository root:

    python3 site/make_data.py docs/data.json TAG COMMIT
    python3 site/make_history.py docs/history.json

TAG is the new tag and COMMIT the commit it names. The page reads the edition, its links to the data files and the build line from these two files. `docs/index.html` names the survey's revision (18, of 24 April 2026) in two places, both at the foot of the page (the edition line and the text under it), and changes only when that revision does.

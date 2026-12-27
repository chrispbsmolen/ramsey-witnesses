"""Write README.md and results/VERIFICATION.md.  Every number is read from results/summary.json,
results/ledger.csv, results/coverage.csv (all written by make_ledger.py), results/selftest_output.txt,
results/crosscheck_output.txt, results/fetch_log.txt and sources/sources.csv."""
import os, csv, json, collections
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
S = json.load(open('results/summary.json'))
led = {r['id']: r for r in csv.DictReader(open('results/ledger.csv'))}
cov = list(csv.DictReader(open('results/coverage.csv')))
src = list(csv.DictReader(open('sources/sources.csv')))   # the closed phase-1 list (table/closed_inputs.csv)
shown = {x['source']: x['credit_shown'] for x in csv.DictReader(open('table/credits_shown.csv'))}
src = [dict(x, name=shown.get(x['source'], x['name'])) for x in src]   # credits shown as table/credits_shown.csv says
src3 = list(csv.DictReader(open('phase3/sources.csv')))   # the phase-3 sources whose files are stored or used
rd = lambda f: open(f).read().strip() if os.path.exists(f) else '(not run)'
fmt = lambda x: '{:,}'.format(int(x))
R = lambda p: 'R(%s)' % p
V = S['ledger_verdicts']; G = ['two-colour, k <= l <= 15', 'two-colour, l > 15', 'multicolour']
US = lambda g: g.replace('colour', 'color')
STAT = ['VERIFIED', 'PARTIAL', 'RECIPE', 'NO_FILE_FOUND']
cov_rows = '\n'.join('| %s | %s | %s |' % (US(g), ' | '.join(str(S['coverage'][g].get(s, 0)) for s in STAT), sum(S['coverage'][g].get(s, 0) for s in STAT)) for g in G)
srcname = {s['source']: s['name'] for s in src}
claims = {(r['parameters'], r['source']): r['where_claimed'] for r in csv.DictReader(open('sources/claims.csv'))}
exc = '\n'.join('| %s | %s | %s (%s%s) | %s | %s | `%s` |' % (R(x['parameters']), fmt(x['verified']), fmt(x['survey_lower']), x['survey_tables'], '; ' + x['other_table_values'] if x['other_table_values'] else '',
                 x['source'], claims.get((x['parameters'], x['source']), 'not recorded'), x['witness']) for x in S['exceeds'])
unclaimed = ' '.join('An unlisted file %s (%s vertices) is also in Tatarevic\'s graphs/ folder; its author claims nothing for it, and it was %s here.' % (u['id'].split('/')[-1], u['n'], 'not checked' if u['verdict'] == 'NOT_CHECKED' else 'checked (%s)' % u['verdict']) for u in S['unclaimed_files'])
data_mb = round(int(rd('results/fetch_log.txt').split('\n')[0].split('bytes ')[1]) / 1e6)
cl_now = __import__('hashlib').sha256(open('clique.c', 'rb').read()).hexdigest()[:16]
blank = '\n'.join('| %s | %s | `%s` | %s |' % (R(x['parameters']), fmt(x['verified']), x['witness'], led[x['witness']]['checked']) for x in S['no_survey_bound_verified'])
unv = '\n'.join('| %s | %s | %s | `%s` | %s |' % (R(x['parameters']), fmt(x['claimed']), fmt(x['survey_lower']) if x['survey_lower'] else 'blank', x['witness'], x['check']) for x in S['unverified_above_survey'])
def miss(g):
    xs = [x for x in S['no_public_witness'] if (lambda r: (len(r) > 2 and g == G[2]) or (len(r) == 2 and ((max(r) <= 15) == (g == G[0])) and g != G[2]))(sorted(map(int, x['parameters'].split(','))))]
    return ', '.join('%s >= %s [%s]%s' % (R(x['parameters']), fmt(x['survey_lower']), x['lower_ref'], ' (recipe)' if x['status'] == 'RECIPE' else '') for x in xs), len(xs)
m0, n0 = miss(G[0]); m1, n1 = miss(G[1]); m2, n2 = miss(G[2])
cons = [r for r in led.values() if r['source'] == 'constructed_here']
cons_rows = '\n'.join('| `%s` | %s | %s | %s | %s |' % (r['file'], R(r['parameters']), r['claimed_bound'], r['n'], r['verdict']) for r in cons)
pc = ', '.join(R(r['parameters']) for r in cov if 'computed here' in r['search_note'] and r['status'] == 'RECIPE')
po = '; '.join('Q_%d has clique number %d' % (o['p'], o['omega']) for o in S['paley_omega'])
import re
AM = [('colour', 'color'), ('Colour', 'Color'), ('licence', 'license'), ('Licence', 'License'), ('neighbour', 'neighbor'), ('labelled', 'labeled'), ('afterwards', 'afterward')]
def us(t):
    for x, y in AM: t = re.sub(r'(?<![A-Za-z/_.])' + x, y, t)
    return t
TITLED = ('Neighbourhood counting',)
src_rows = '\n'.join('| %s | %s | %s | %s |' % (s['name'] if any(t in s['name'] for t in TITLED) else us(s['name']), s['where'], us(s['license found']), us(s['here'])) for s in src + src3)
by_src = '\n'.join('| %s | %s |' % (k, ', '.join('%s %s' % (kk, vv) for kk, vv in sorted(v.items()))) for k, v in S['ledger_by_source'].items())
part_rows = '\n'.join('| %s | %s | %s | %s |' % (R(x['parameters']), fmt(x['survey_lower']), fmt(x['claimed']), x['check']) for x in S['partial'])
with open('table/cells.csv', newline='') as h:
    tcells = list(csv.DictReader(h))
tcount = collections.Counter(c['status_now'] for c in tcells)
tcur = open('table/CURRENT.md').read()
tabove = tcur.split("## Checked witnesses above the survey's table\n\n")[1].split('\n\n')[0]
with open('table/intake.csv', newline='') as h:
    tint = collections.Counter(r['decision'] for r in csv.DictReader(h))

# Summary by table of the survey. SURVEY_TABLES is the list of the survey's tables (revision 18), in its order.
# The classical cells are counted from table/cells.csv (column survey_tables, as written there), the other tables
# from the column label of the five phase3/coverage*.csv files.
SURVEY_TABLES = ['Ia', 'Ib', 'IIa', 'IIb', 'IIc', 'IIIa', 'IIIb', 'IVa', 'IVb', 'IVc', 'Va', 'Vb', 'VI', 'VII', 'VIII',
                 'IXa', 'IXb', 'X', 'XIa', 'XIb', 'XII', 'XIII']
T_STATUS = ['survey value: witness checked by two checkers', 'survey value: witness checked by one checker',
            'survey value: no checked witness', 'no survey value']
T_ORDER = ['Ia', 'IIa', 'IIa/Ia', 'IIb', 'IIc', 'IIc/Ia', 'IIIa', 'XIa', 'XIb', 'XIII', 'text', '']
assert set(c['survey_tables'] for c in tcells) == set(T_ORDER) and set(c['status_now'] for c in tcells) == set(T_STATUS)
sum1 = ['| `survey_tables` | cells | witness checked by two independent checkers | witness checked by one checker '
        '| no witness checked here | no survey value |', '|---|---|---|---|---|---|']
for t in T_ORDER:
    here = [c for c in tcells if c['survey_tables'] == t]
    sum1.append('| %s | %d | %s |' % (t or '(blank)', len(here),
                                      ' | '.join(str(sum(1 for c in here if c['status_now'] == s)) for s in T_STATUS)))
sum1.append('| all | %d | %s |' % (len(tcells), ' | '.join(str(tcount[s]) for s in T_STATUS)))
P3_FILES = ['phase3/coverage_III.csv', 'phase3/coverage_IV.csv', 'phase3/coverage.csv', 'phase3/coverage_VI_X.csv',
            'phase3/coverage_XII_XIII.csv']
P3_LABELS = ['VERIFIED', 'CITED', 'CONJECTURE']
p3 = []
for f in P3_FILES:
    with open(f, newline='') as h:
        p3 += [dict(r, file=f) for r in csv.DictReader(h)]
assert all(r['label'] in P3_LABELS or r['label'].startswith('SAME AS ') for r in p3)
p3_tables = [t for t in SURVEY_TABLES if any(r['table'] == t for r in p3)]
assert set(r['table'] for r in p3) == set(p3_tables) and p3_tables == SURVEY_TABLES[5:18] + ['XII', 'XIII']
# every table of the survey except Ib has rows in table/cells.csv, in the phase-3 files, or in both
t_named = set(x for c in tcells for x in c['survey_tables'].split('/')) - {'', 'text'}
assert t_named | set(p3_tables) == set(SURVEY_TABLES) - {'Ib'}
# rows of the second table that point to a row counted elsewhere
cell_keys = set(c['cell'] for c in tcells)
n_first = n_xii = 0
for r in p3:
    if r['label'] in ('SAME AS CLASSICAL CELL', 'SAME AS INTAKE CELL'):
        m = re.search(r'table/cells\.csv row "([^"]+)"', r['notes'])
        assert m and m.group(1) in cell_keys, r
        n_first += 1
    elif r['label'] == 'SAME AS TABLE XII CELL':
        assert r['table'] == 'XIII' and any(x['table'] == 'XII' and x['cycles'] == r['cycles'] for x in p3), r
        n_xii += 1
    else:
        assert not r['label'].startswith('SAME AS '), r
# The rows of the phase-3 files are compared with the transcription of the survey's entries. Every entry with a
# lower side (an exact value or a lower bound) has a row, and no entry with an upper bound only and no formula has one.
with open('phase3/cells_DS1rev18_tables_III_XIII.csv', newline='') as h:
    tr = list(csv.DictReader(h))
assert set(r['kind'] for r in tr) == {'exact', 'bounds', 'formula'} and set(r['table'] for r in tr) == set(p3_tables)
def tr_key(r):
    if r['table'] == 'XIII':
        m = re.match(r'(\d+) colors, (C\d+)$', r['G'])
        return (r['table'], ','.join([m.group(2)] * int(m.group(1))))
    if r['table'] == 'XII':
        return (r['table'], r['G'])
    return (r['table'], r['G'] + ',' + r['H'])
def p3_key(r):
    return (r['table'], r['cycles'] if r.get('cycles') else r['G'] + ',' + r['H'])
tr_lower = [r for r in tr if r['kind'] == 'exact' or (r['kind'] == 'bounds' and r['lower'].strip())]
tr_upper = [r for r in tr if r['kind'] == 'bounds' and not r['lower'].strip()]
tr_formula = [r for r in tr if r['kind'] == 'formula']
assert all(r['upper'].strip() for r in tr_upper)
assert len(set(tr_key(r) for r in tr_lower)) == len(tr_lower)
assert set(tr_key(r) for r in tr_lower) == set(p3_key(r) for r in p3)
assert not (set(tr_key(r) for r in tr_upper + tr_formula) & set(p3_key(r) for r in p3))
n_lower, n_upper, n_formula = len(tr_lower), len(tr_upper), len(tr_formula)
def p3row(name, rows, files):
    return '| %s | %d | %s | %d | %s |' % (
        name, len(rows), ' | '.join(str(sum(1 for r in rows if r['label'] == l)) for l in P3_LABELS),
        sum(1 for r in rows if r['label'].startswith('SAME AS ')), files)
sum3 = ['| survey table | rows | VERIFIED | CITED | CONJECTURE | a label that begins SAME AS | file |',
        '|---|---|---|---|---|---|---|']
for t in p3_tables:
    rows = [r for r in p3 if r['table'] == t]
    files = sorted(set(r['file'] for r in rows))
    assert len(files) == 1
    sum3.append(p3row(t, rows, '`%s`' % files[0]))
sum3.append(p3row('all', p3, ''))

current = '\n'.join([
    '## Current table', '',
    '`table/` holds one table of record: the phase-1 results of 4 November 2026, phase 2',
    '(closed at commit c220722 by its Amendment 11), and the intake under `registration/REGISTRATION_intake.md`. The intake',
    "holds the items in flight at phase 2's close and everything received or found since, each in its own row. The",
    'third-party files and claims that phase 2 recorded only in its notes, search records or check logs stay there, and',
    'each is entered when its file has been fetched at a fixed address and checked here. It is',
    'written by `table/make_register.py` and checked by',
    '`table/check_register.py`, and its columns are described in `table/COLUMNS.md`. Each row says exactly what was',
    'checked and how. The word VERIFIED is used only with the meaning a registration gives it (`registration/`). It',
    'stands in the dated sections below, in the count of phase-3 labels in this section, and in the columns of the',
    'table that copy a phase label unchanged.', '',
    '| survey value (revision 18) | cells |', '|---|---|',
    '| witness checked by two independent checkers | %d |' % tcount['survey value: witness checked by two checkers'],
    '| witness checked by one checker | %d |' % tcount['survey value: witness checked by one checker'],
    '| no witness checked here | %d |' % tcount['survey value: no checked witness'],
    '| no survey value | %d |' % tcount['no survey value'], '',
    'The survey (revision 18) numbers its tables ' + ', '.join(SURVEY_TABLES[:12]) + ',',
    ', '.join(SURVEY_TABLES[12:-1]) + ' and ' + SURVEY_TABLES[-1] + '.',
    'Table Ib gives upper bounds and is not counted below. Every other table has rows in `table/cells.csv` or in the',
    'five `phase3/coverage*.csv` files, counted in the two tables below. The first counts the %d cells above by the' % len(tcells),
    'column `survey_tables` of `table/cells.csv`, as written there. The second counts the rows of the five',
    '`phase3/coverage*.csv` files (Tables IIIa to X, XII and XIII, phase 3, described below) by their column `label`.',
    'The two tables are not to be added. In the second, the %d rows labeled SAME AS CLASSICAL CELL or SAME AS INTAKE' % n_first,
    'CELL each point to a row of `table/cells.csv`, and the %d labeled SAME AS TABLE XII CELL each point to a row of' % n_xii,
    'Table XII.', '',
    '\n'.join(sum1), '', '\n'.join(sum3), '',
    "Checked witnesses that give more than the survey's table. AI tools used: Yes where the credited authors say that",
    'they used AI tools in the work that found the result. Unclear where they say they used AI tools but not whether for',
    'that work. Blank where they do not say so. A file built here from a published construction, or typed in from a',
    'printed paper, has the answer of the published work, and the four files found here by search say Yes.',
    '`table/ai_tools.csv` says where each answer was given.',
    '', tabove, '',
    'Intake: %d accepted, %d pending, %d recorded as claims with no file checked here'
    % (tint['accepted'], tint['pending'], tint['noted']) + ' (`table/CURRENT.md`). To submit a lower bound, open a GitHub issue',
    'with the template "Submit a lower bound".'])
phase2 = rd('phase2/README_section.md') + '\n' if os.path.exists('phase2/README_section.md') else ''
phase3 = rd('phase3/README_section.md') + '\n' if os.path.exists('phase3/README_section.md') else ''
fl = rd('results/fetch_log.txt').split('\n'); fetch_ok = sum(1 for l in fl if l.startswith('OK ')); fetch_n = len(fl) - 1

readme = f'''# ramsey-witnesses

An exact checker for lower-bound witnesses of small Ramsey numbers, the results of running it on the public
witness files found, and a table of every lower bound in Radziszowski's dynamic survey *Small Ramsey Numbers*
(Electron. J. Combin. DS1, revision 18, 24 April 2026) with whether a public witness for it was verified here.

A witness for R(k_1, ..., k_r) >= n + 1 is a coloring of the edges of K_n with r colors and no K_(k_i) in
color i; for two colors, a graph on n vertices with no K_k and no independent set of size l. `verify_ramsey.py`
decides this exactly: for each color class the C program `clique.c` (bitset branch and bound with greedy-coloring
bounds) searches for a clique of the forbidden size. `selftest.py` checks the solver against networkx on random
graphs and on planted cliques and corrupted witnesses; `crosscheck.py` rechecks some witnesses with networkx, which
shares no solver code with `clique.c`.

## Edition of 26 December 2026, third release

This release, tagged `table-2026-12-26c`, adds two graphs by Sam Barnes (GitHub issues #10 and #11), each checked by
two checkers on every color. R(K5-e,K9) >= 81 comes from a graph on 80 vertices. It is above the survey's 75 [Ea1] in
Table IIIa. R(K10,K5-e) >= 93 comes from a graph on 92 vertices. The survey states no lower bound for that cell, and
the largest that its entries yield is 92, from R(4,10) >= 92 (Harborth and Krause), since K5-e contains K4.

## Edition of 26 December 2026, second release

This release, tagged `table-2026-12-26b`, adds a checked witness for R(3,44), above the survey's lower bound of 339:
R(3,44) >= 348. It is the certificate of Coniglio, Furini, Ljubić, San Segundo, Thürauf and Traversi
(arXiv:2608.18769), checked here by one exact checker, `clique.c`, on every color, under Amendment 2 of
`registration/REGISTRATION_intake.md`. 20 of the 25 certificates in Table 7 of that paper are now in the table.
R(3,45) to R(3,49) have not been checked here.

## Edition of 26 December 2026

This edition, tagged `table-2026-12-26`, adds two colorings by Yair Nik Atala Ríos (GitHub issues #8 and #9), each
checked by two checkers on every color. R(K4,K4,K4-e) >= 58 comes from a coloring of K57. It is above the survey's 55
and above the 56 of Julian Germek's coloring of 22 December, which stays an accepted witness. R(C4,K4,K4) >= 53 comes
from a coloring of K52. It is above the survey's 52 (Xu, Shao and Radziszowski).

## Edition of 22 December 2026, second release

This release, tagged `table-2026-12-22b`, adds R_5(K2,3) >= 43, a coloring of K42 by Daniel Kirtchakov (GitHub issue
#6), under Amendment 4 of `registration/REGISTRATION_intake.md`, which takes in lower bounds the survey does not state
and was published on its own before this release. The survey states no lower bound for R_5(K2,3). The largest that
its entries yield is R_5(K2,3) >= 34, from its item 6.6(b) at k = 4 with one added color (Chung and Graham, and
Lazebnik and Mubayi). The coloring is checked by two checkers on every color.

It also adds the colorings that Harborth and Krause print for R(4,10) >= 92 and R(5,8) >= 101 (HaKr1, Tables 6 and
8), typed in from the paper and checked by two checkers. Each is the same graph as the witness found here by search,
which stays as a second witness (`CORRECTIONS.md`, 22 December 2026).

## Edition of 22 December 2026

This edition, tagged `table-2026-12-22`, adds R(K4,K4,K4-e) >= 56, a coloring of K55 by Julian Germek (GitHub issue
#7), above the value 55 given in the text of the survey (6.5(c)). It is checked by two checkers on every color.

## Edition of 21 December 2026

This edition, tagged `table-2026-12-21`, writes the names of two of the authors of arXiv:2608.18769 as they write
them, Ljubić and Thürauf (`CORRECTIONS.md`). No bound, file or check changed.

## Edition of 20 December 2026

This edition, tagged `table-2026-12-20`, adds checked witnesses for R(3,33) to R(3,38), each above the survey's lower
bound: R(3,33) >= 230, R(3,34) >= 239, R(3,35) >= 253, R(3,36) >= 261, R(3,37) >= 272 and R(3,38) >= 281. They are
the certificates of Coniglio, Furini, Ljubić, San Segundo, Thürauf and Traversi (arXiv:2608.18769), each checked here
by one exact checker, `clique.c`, on every color, under Amendment 2 of `registration/REGISTRATION_intake.md`. The
table labels them One checker, and their check records are in `intake/checks/`. 19 of the 25 certificates in Table 7
of that paper are now in the table. R(3,44) is still being checked. R(3,45) to R(3,49) have not been checked here.

## Edition of 19 December 2026, second release

This edition, tagged `table-2026-12-19b`, adds the column AI tools used. It says Yes where the credited authors say
that they used AI tools in the work that found the result, Unclear where they say they used AI tools but not whether
for that work, and is blank where they do not say so (`table/ai_tools.csv`, intake Amendment 3). A file built here
from a published construction, or typed in from a printed paper, has the answer of the published work. AI tools were
used in the searches that found the four files found here by search: R(4,10), R(5,8), R(4,17) and R(3,3,3,7) in
`phase2/coverage.csv`. The credit of Nagda, Raghavan and Thakurta is shown without the name of the tool
(`CORRECTIONS.md`). No bound, file or check changed.

## Edition of 19 December 2026

This edition, tagged `table-2026-12-19`, adds checked witnesses for R(3,39) to R(3,43), each above the survey's lower
bound: R(3,39) >= 294, R(3,40) >= 305, R(3,41) >= 317, R(3,42) >= 327 and R(3,43) >= 340. They are the certificates of
Coniglio, Furini, Ljubić, San Segundo, Thürauf and Traversi (arXiv:2608.18769). Each was checked here by one exact
checker, `clique.c`, on every color, under Amendment 2 of `registration/REGISTRATION_intake.md`, which was written
after the check had been run. The table labels them One checker. Their check records are in `intake/checks/`.
The certificate for R(3,44) is still being checked.

## Edition of 14 December 2026

This edition, tagged `table-2026-12-14`, has rows for every table of revision 18 of the survey that gives lower
bounds. Table Ib gives upper bounds only and has none. Each row of `table/cells.csv` and of the five
`phase3/coverage*.csv` files says whether a witness for it was checked here and how, and the current table below
counts the rows of each kind. New bounds and corrections are added in later editions, each tagged with its date. To submit
a lower bound or report an error, open a GitHub issue or write to chrispbsmolen@gmail.com.

## How to use this

Nothing needs installing to read the table: it is on this page, and every file can be viewed or downloaded from the
browser.

1. Find the Ramsey number in `table/register.csv`, which has one row for every witness file listed here: the number
   (column `cell`), the bound it gives, the file or its address, and who made it. GitHub shows it as a table you can search.
   `table/CURRENT.md` and the current table below summarize where each number stands, and `table/cells.csv` has one
   row for each number it covers. The five `phase3/coverage*.csv` files, described under Phase 3 below, have rows for
   the survey's Tables IIIa to X, XII and XIII. By the transcription in `phase3/cells_DS1rev18_tables_III_XIII.csv`,
   each of the {n_lower} entries of those tables that have a lower side (an exact value or a lower bound) has a row in
   them. The {n_upper} entries with an upper bound only and the {n_formula} formulas have no row in them.
2. Open the file named in the row's `file` column. Most are graph6 (`.g6`, a graph) or `.colormat` (n lines of n
   digits, the digit in row i, column j being the color of edge ij); `.gz` files are gzip-compressed. The
   `.lengths.gz` files and the other formats are described in `phase2/README.md` (File formats) and at the top of
   `verify_ramsey.py`. The `check_record` column names each witness's check record. For the witnesses entered since
   21 November 2026 it is a folder `intake/checks/<id>/`, except R(3,3,16), whose record is in `phase2/CHECKS.md`.
3. To check a graph6 or colormat file yourself (Python 3 with numpy, and a C compiler):
   `python3 verify_ramsey.py g6 FILE k,l` for a graph, or `python3 verify_ramsey.py colormat FILE k1,k2,...` for a
   coloring. `verify_ramsey.py` lists the other formats it reads at its top, and `phase2/check_phase2.py` also reads
   the `.lengths.gz` files. `verify_ramsey.py` checks cliques only; a witness whose forbidden graphs are not all
   complete (the phase-3 tables, and intake rows such as R_6(C4)) is checked with
   `intake/subgraph/check_subgraph_colormat.py`, as `intake/subgraph/README.md` describes.

The current table comes first. The dated sections after it are kept, with their dates added to the headings: the results of 4 November 2026
(phase 1), and phase 2 (7 to 21 November 2026), which added witnesses, checks and notes for the 105 cells that had no
public witness then and is kept in `phase2/`. Three statements, one of them in the License section, are corrected and
recorded in `CORRECTIONS.md`.

{current}

## Results of 4 November 2026 (phase 1)

{fmt(S['manifest_witnesses'])} witnesses are listed in `sources/manifest.csv` ({S['committed']} of them are in this repository; the others are
downloaded from their original URLs by `fetch_data.py`, and all {fetch_n} downloads matched the recorded SHA-256, `results/fetch_log.txt`).
Verdicts (`results/ledger.csv`, one row per witness file or per entry of a file holding several):

| verdict | witnesses |
|---|---|
| PASS: every color class checked, no forbidden clique | {V.get('PASS', 0)} |
| PARTIAL: only some color classes checked, those passed | {V.get('PARTIAL', 0)} |
| NOT_COMPLETED: check started, stopped at the time limit | {V.get('NOT_COMPLETED', 0)} |
| NOT_CHECKED: located, no check run here | {V.get('NOT_CHECKED', 0)} |
| FAIL | {V.get('FAIL', 0)} |

McKay's files hold many graphs each; counting every graph checked, {fmt(S['graphs_pass'])} graphs passed.

Every lower bound in the survey's tables Ia, IIa, IIb, IIc, XIa, XIb and the bounds listed in its section 6.1
(`results/coverage.csv`, {S['survey_cells_with_lower_bound']} cells with a lower bound L; a witness needs L - 1 vertices):

| cells | VERIFIED | PARTIAL | RECIPE | NO_FILE_FOUND | total |
|---|---|---|---|---|---|
{cov_rows}

- VERIFIED: a witness of at least the survey's strength passed here.
- PARTIAL: a public witness of that strength was found, but its check here is incomplete or was not run.
- RECIPE: no witness file of that strength was found; the survey or the cited paper describes a construction.
- NO_FILE_FOUND: the survey gives this bound with its reference; no public witness file was found here. This says
  nothing about the bound itself. (Sources searched: `sources/sources.csv`.)

Only witnesses for exactly the cell's parameters are counted. The survey is the reference point only; these are
statements about public files, checked on the dates in `results/VERIFICATION.md`.

### Public witnesses above the survey's table (4 November 2026)

These witness files passed here and give a larger lower bound than the survey's table entry:

| number | bound from the witness | survey (table) | source | where claimed | witness |
|---|---|---|---|---|---|
{exc}

Survey revision 18 is dated 24 April 2026. The files of Coniglio, Furini et al. (arXiv:2608.18769, August 2026),
of fritzcremer/ramsey-lower-bounds (arXiv:2610.12122, October 2026) and of Lachy-Dauth/ramsey-neighbourhood-counting
(repository commit of 26 October 2026) appeared after it, and the AlphaEvolve values above are those of the
repository files and of version 5 of arXiv:2603.09172, not the values the survey cites. So this list is of files
newer than the survey or not cited in it, not of omissions from the survey.

### Witnesses for cells the survey leaves blank (4 November 2026)

| number | bound from the witness | witness | checked |
|---|---|---|---|
{blank}

### Public files above the survey that were not fully checked here (4 November 2026)

| number | bound the file would give | survey | witness | check here |
|---|---|---|---|---|
{unv}

{unclaimed}

### Survey lower bounds with no public witness found on 4 November 2026

The section Phase 2 below gives the status of each of these cells on 16 November 2026.

No witness file of the survey's strength was found for these (in brackets the survey's reference; "recipe" marks
a construction described in the survey or the cited paper). Two-color with k <= l <= 15 ({n0}): {m0}.

Two-color with l > 15 ({n1}): {m1}.

Multicolor ({n2}): {m2}.

### Witnesses constructed here (4 November 2026)

`constructions/build.py` builds these deterministically (Paley graphs Q_p and the doubling of Q_p on 2p + 2 vertices
described in the survey, the 5-cycle, the GF(16) cube-coset coloring of K_16, the cubic-residue graph on Z_127 and the cube-coset coloring
of K_127):

| file | number | bound | vertices | verdict |
|---|---|---|---|---|
{cons_rows}

`constructions/paley_omega.py` computes the clique numbers of larger Paley graphs exactly ({po}); with the doubling
construction these give the survey's bounds for {pc}, whose graphs were not built or checked here by 4 November (status RECIPE). Phase 2 built them, and their status on 16 November is in the section Phase 2.

{phase2}
{phase3}
## Usage

Python 3 with numpy and networkx (`requirements.txt`), a C compiler (`clique.c` is compiled on first use) and,
for Kuznetsov's circulants, `pdftotext` from poppler. Run every script from the repository root.

```
python3 selftest.py                    # results/selftest_output.txt
python3 verify_ramsey.py FORMAT FILE K1,K2[,...] [INDEX]
python3 fetch_data.py [SOURCE ...]     # data/ (about {data_mb} MB), results/fetch_log.txt
python3 run_ramsey.py RUN [--quick] [--max-n N] [--source S ...] [--id ID ...]   # results/runs/RUN.jsonl
python3 crosscheck.py                  # results/crosscheck_output.txt
python3 constructions/build.py         # rebuilds constructions/witnesses/
python3 make_ledger.py                 # results/ledger.csv, coverage.csv, summary.json
python3 make_readme.py                 # this file and results/VERIFICATION.md
python3 phase2/make_phase2.py          # phase2/COVERAGE.md, phase2/CHECKS.md, phase2/summary.json (run before make_readme.py)
python3 phase2/check_phase2.py         # phase2/results/: the repository checker on every phase-2 witness file
```

A full `run_ramsey.py` without `--quick` takes hours: the cloud run took about {fmt(round(S['runs']['cloud']['seconds'], -2))} s in all, with a
time limit of 1800 s per file, and the independence halves of the large AlphaEvolve witnesses took up to about
{round(S['mac_max_half_seconds'] / 60)} minutes each on a separate machine (`tools/run_hard.py`).

`survey/` holds the survey's lower bounds as extracted from the tables (with their reference tags) and
`survey/search_notes.csv` the notes from the search for each witness. `tools/run_hard.py` is the script used for
the large AlphaEvolve witnesses on a separate machine.

## Sources and licenses

| source | where | license found | here |
|---|---|---|---|
{src_rows}

Files of the other sources are identified by URL and SHA-256 in `sources/manifest.csv`, or, for the phase 3 sources
that are fetched and not stored, in `phase3/fetch_*.sh` and `phase3/build_*.py`, or, for the sources read for Tables XII
and XIII, in `phase3/VERIFICATION_LOG_XII_XIII.md`, and are not redistributed. The survey and the papers are not included.

The phase-2 witness files are listed with their source, page or table, license or credit in
`phase2/witnesses/manifest.csv` and `phase2/coverage.csv`. They use the constructions and data of:

- Calkin, Erdos and Tovey
- Kolodyazhny
- Kuznetsov
- Wu, Su, Luo and Xu
- Lindsay and Cain
- Ihringer
- Su, Li, Luo and Li
- Li Mingbo and Li Yusheng
- Xu, Xie, Exoo and Radziszowski
- Xu, Shao and Radziszowski
- Xu and Radziszowski
- Shearer, and Mathon
- Luo, Su and Li
- Paley, Kalbfleisch, Hill and Irving, Giraud, Chung, and Robertson
- Exoo, Exoo and Tatarevic, and Tatarevic
- Rowley
- Courties
- Fredricksen and Sweet
- Ageron, Casteras, Pellerin, Portella, Rimmel and Tomasik
- Codish, Frank, Itzhakov and Miller
- Kreher, Li and Radziszowski
- Dauth

Please cite them for their results.

## Credit, corrections and removal

Every result here names its source; please cite the original authors for their results. Corrections, missing or
wrong credit, and requests to change or remove anything (including a request to stop linking a file) are welcome as
a GitHub issue or by email to the maintainer, Christopher Smolen (independent researcher, ORCID 0009-0002-9537-7961),
chrispbsmolen@gmail.com. A file whose author objects to its inclusion is removed. Every such change is recorded,
with its date and reason, in `CORRECTIONS.md`.

## License

MIT (`LICENSE`) for this repository's own code and text. Third-party files keep their own licenses or terms, recorded
with them: in `third_party/` the NOTICE file of each folder, in `phase2/witnesses/` the license column of
`phase2/witnesses/manifest.csv`, in `intake/witnesses/` its `NOTICE.md`, in `phase3/witnesses/III/`,
`phase3/witnesses/IV/`, `phase3/witnesses/VI_X/` and `phase3/witnesses/XII_XIII/` the NOTICE file in `third_party/` of
the witness's source (`circulant-Ramsey` for Van Overberghe's graphs, `fidytek` for the Fidytek and Graff datasets,
`google-research` for the converted R(3,15) witness, `ramsey-books-wheels` for McKinley's graph, `wesley-book-ramsey` for
Wesley's graphs, `sun-ars-combinatoria-84` for the colorings from the two papers of Sun and coauthors,
`yang-rowlinson-jcmcc-11` for the coloring from Yang and Rowlinson), the source being
named on the witness's row of `phase3/coverage_III.csv`, `phase3/coverage_IV.csv`, `phase3/coverage_VI_X.csv` or
`phase3/coverage_XII_XIII.csv`, and for third-party inputs and copies kept
elsewhere in `phase2/` (for example `phase2/witnesses/inputs/` and the files sent by their authors in
`phase2/scripts_as_run/`) the row or note that uses them, with its credit.

Christopher Smolen, November 2026.
'''
open('README.md', 'w').write(readme)

runs = S['runs']
run_desc = {'cloud': 'cloud machine, 3 November 2026, working layout (paths rewritten for this repository, per-graph records of McKay files merged per file)',
            'cloud_constructions': 'cloud machine, 3 November 2026, constructions built then',
            'mac': 'separate machine (Mac), tools/run_hard.py, one process per half',
            'repo': 'this repository, 4 November 2026, after fetch_data.py: run_ramsey.py repo --quick --max-n 300 (a first pass under a looser quick rule was stopped by hand during the first check of furini/R_3_33_graphSize_229.clq, which wrote no record; the run then resumed under the current rule; constructions/cubic3_127_R4_4_4.txt was added afterward with --id)'}
run_rows = '\n'.join('| %s | %s | %s | %s | %s | %s |' % (k, run_desc.get(k, ''), v['records'], fmt(v['graphs_pass']), v['seconds'], '; '.join(us(x) for x in S['run_verifiers'].get(k, []))) for k, v in runs.items())
hard = [r for r in led.values() if r['runs'] and 'mac' in r['runs'].split(';')]
hard_rows = '\n'.join('| `%s` | %s | %s | %s |' % (r['id'], r['verdict'], r['checked'], r['detail']) for r in hard)
nc = [r for r in led.values() if r['verdict'] in ('NOT_COMPLETED', 'NOT_CHECKED')]
nc_rows = '\n'.join('| `%s` | %s | %s | %s |' % (r['id'], R(r['parameters']), r['verdict'], r['detail']) for r in nc)
samp = [r for r in led.values() if r['detail'].startswith('graphs checked')]
samp_rows = '\n'.join('| `%s` | %s | %s | %s |' % (r['id'], fmt(r['graphs_in_file']), r['graphs_checked'], 'line numbers divisible by %s, from 0' % r['detail'].split()[3].split('-')[0]) for r in samp)
ver = f'''# Verification record

## Runs

| run | where and how | records | graphs passed (all color classes) | seconds | verifier (SHA-256 prefixes) |
|---|---|---|---|---|---|
{run_rows}

The cloud runs used an earlier layout of the same code (`verify_ramsey.py` before it was tidied for this
repository). Every run used `clique.c` with SHA-256 34b72631979d0ebfdb871d8e04fc62a3547477aef96b945d71b91ec30a147c6c
(for the Mac run, the copy kept on that machine was hashed afterward and is identical). After all runs the header
comment of `clique.c` was corrected (it described a MAX output line the program never prints); the code is unchanged,
and the file's SHA-256 prefix is now {cl_now}. The repository run rechecked {S['rerun_overlap']} witnesses that the
earlier runs had also checked: {len(S['rerun_disagreements'])} differences in verdict or vertex count. It also checked
{len(S['repo_run_new_ids'])} witnesses for the first time: {', '.join('`%s`' % i for i in S['repo_run_new_ids'])}.
Every record carries the SHA-256 of the file it checked, and `make_ledger.py` stops if one differs from the manifest.

## Large witnesses checked in halves

On the separate machine each half (no K_k; no independent l-set, by searching the complement) ran as its own
process with no time limit. `tools/run_hard.py` reads files named `Rk_l_geB.txt`, so the AlphaEvolve files
`R(k, l) >= B.txt` were copied under those names with their contents unchanged; its records carry the SHA-256 of
each file, and they are matched to `sources/manifest.csv` by that hash. {S['mac_half_runs']} half runs are recorded, {S['mac_duplicate_half_runs']} of them repeats of a half with the same output.
Only what is listed was checked; the other halves were not run to completion.

| witness | verdict | checked | solver detail |
|---|---|---|---|
{hard_rows}

## Not completed or not checked

| witness | number | verdict | note |
|---|---|---|---|
{nc_rows}

## Sampled graph6 files

Files with more than 3,000 graphs were sampled (all other graph6 files were checked line by line in full):

| file | graphs in file | graphs checked | selection |
|---|---|---|---|
{samp_rows}

## Checks on the checker

`selftest.py`:

```
{rd('results/selftest_output.txt')}
```

`crosscheck.py` (networkx only, no shared solver code):

```
{rd('results/crosscheck_output.txt')}
```

Downloads (`fetch_data.py`, `results/fetch_log.txt`): {fetch_ok} of {fetch_n} witnesses matched the recorded SHA-256.

## What this does not show

- Nothing about upper bounds, or about whether a bound is the best known; the survey is the reference point only.
- A NOT_CHECKED or PARTIAL row says nothing either way about that file.
- NO_FILE_FOUND and "no public witness found" mean none was found in the sources listed in `sources/sources.csv`; witnesses may
  exist in papers, theses or private files that were not searched or could not be retrieved.
- For sampled McKay files only the sampled graphs were checked; for complete sets the completeness claimed by the
  source was not checked.
'''
open('results/VERIFICATION.md', 'w').write(ver)
print(readme[:400])

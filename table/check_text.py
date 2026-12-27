"""Text checks run before every push: line endings, American spelling, no em dash and no home-folder path in this
repository's own prose.

Copies keep their original text and are not checked for spelling: logs, scripts as run, and third-party files.
The registration pages in the list EDITIONS are not checked for spelling either. Paths, file names, code and quoted titles are skipped by rule.
Code written for phase 3 from Tables IV on (CODE) is checked for spelling and em dashes too, comments and strings
alike. With --commits RANGE, the messages of the commits in RANGE are checked the same way.
Run from anywhere: python3 table/check_text.py [--commits RANGE]
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

CRLF = ['phase2/coverage.csv', 'phase2/witnesses/manifest.csv', 'phase2/checks/logs/INDEX.csv',
        'phase2/scripts_as_run/INDEX.csv', 'phase2/above_survey.csv', 'sources/manifest.csv', 'survey/search_notes.csv',
        'results/coverage.csv', 'table/register.csv', 'table/cells.csv', 'table/claims.csv', 'table/intake.csv',
        'table/closed_inputs.csv', 'table/phase2_entered.csv', 'table/ai_tools.csv', 'table/credits_shown.csv', 'phase3/coverage.csv',
        'phase3/cells_V.csv', 'phase3/cells_DS1rev18_tables_III_XIII.csv', 'phase3/coverage_III.csv', 'phase3/coverage_IV.csv',
        'phase3/coverage_VI_X.csv', 'phase3/coverage_XII_XIII.csv']
PROSE = ['README.md', 'CORRECTIONS.md', 'CITATION.cff', 'phase2/README.md', 'phase2/NOTES.md', 'phase2/COVERAGE.md',
         'phase2/CHECKS.md', 'table/COLUMNS.md', 'table/CURRENT.md', 'registration/README.md',
         'registration/REGISTRATION_intake.md', 'intake/witnesses/NOTICE.md', '.github/ISSUE_TEMPLATE/submit_a_lower_bound.md',
         'phase3/README.md', 'phase3/README_section.md', 'phase3/COVERAGE.md', 'phase3/VERIFICATION_LOG.md',
         'intake/subgraph/README.md', 'phase3/checker_tests/README.md', 'phase3/COVERAGE_III.md',
         'phase3/VERIFICATION_LOG_III.md', 'phase3/checker_tests_III/README.md', 'third_party/circulant-Ramsey/NOTICE.md',
         'third_party/fidytek/NOTICE.md', 'phase3/COVERAGE_IV.md', 'phase3/VERIFICATION_LOG_IV.md',
         'phase3/checker_tests_IV/README.md', 'phase3/search_IV/README.md', 'phase3/COVERAGE_VI_X.md',
         'phase3/VERIFICATION_LOG_VI_X.md', 'phase3/checker_tests_VI_X/README.md', 'phase3/search_VI_X/ATTEMPTS.md', 'phase3/sources.csv', 'third_party/apache-2.0/NOTICE.md',
         'third_party/ramsey-books-wheels/NOTICE.md', 'third_party/wesley-book-ramsey/NOTICE.md',
         'third_party/google-research/NOTICE.md', 'third_party/lachy-dauth/NOTICE.md', 'phase3/COVERAGE_XII_XIII.md',
         'phase3/VERIFICATION_LOG_XII_XIII.md', 'phase3/checker_tests_XII_XIII/README.md', 'phase3/search_XII_XIII/README.md',
         'third_party/sun-ars-combinatoria-84/NOTICE.md',
         'third_party/yang-rowlinson-jcmcc-11/NOTICE.md']
BRITISH = re.compile(r'colour|licence|neighbour|labelled|labelling|afterwards|behaviour|favour|honour|centre|'
                     r'organis|recognis|summaris|minimis|maximis|optimis|analyse|stabilis|catalogue|modelling|'
                     r'travelled|whilst|amongst|programme|artefact', re.I)
TITLES = ['Neighbourhood counting and new bounds for small three-colour Ramsey numbers',
          'A 3-colouring of K55 showing R(K4, K4, K4-e) >= 56',
          'A 5-colouring of K_42 with no monochromatic K_{2,3}: R_5(K_{2,3}) ≥ 43',
          'A 3-colouring of K57 showing R(K4, K4, K4-e) >= 58',
          'A 3-colouring of K52 showing R(C4, K4, K4) >= 53']

CODE = ['phase3/build_IV.py', 'phase3/make_IV.py', 'phase3/fetch_IV.sh', 'phase3/run_IV_mac.sh',
        'phase3/search_IV/circ.c', 'phase3/search_IV/bc.c', 'phase3/search_IV/bc1.c', 'phase3/search_IV/sa.c',
        'phase3/search_IV/er_delete.py', 'intake/subgraph/kst.c', 'intake/subgraph/kst_count.py',
        'intake/subgraph/test_kst.py', 'phase3/build_VI_X.py', 'phase3/graphs_VI_X.py', 'phase3/make_VI_X.py',
        'phase3/fetch_VI_X.sh', 'phase3/run_VI_X_mac.sh', 'phase3/search_VI_X/circ_search.py',
        'phase3/search_VI_X/sat_search.py', 'phase3/search_VI_X/run_searches.sh', 'intake/checks/2026-12-09_kirtchakov_R6_C4_n36/convert.py',
        'intake/checks/2026-12-09_kirtchakov_R6_C4_n36/canon.py', 'intake/checks/2026-12-09_kirtchakov_R6_C4_n36/run_check.sh',
        'intake/checks/2026-12-22_germek_K4_K4_K4-e_n55/convert.py', 'intake/checks/2026-12-22_germek_K4_K4_K4-e_n55/canon.py',
        'intake/checks/2026-12-22_germek_K4_K4_K4-e_n55/run_check.sh',
        'intake/checks/2026-12-22_kirtchakov_R5_K2_3_n42/convert.py', 'intake/checks/2026-12-22_kirtchakov_R5_K2_3_n42/canon.py',
        'intake/checks/2026-12-22_kirtchakov_R5_K2_3_n42/run_check.sh',
        'intake/checks/2026-12-26_atala_K4_K4_K4-e_n57/convert.py', 'intake/checks/2026-12-26_atala_K4_K4_K4-e_n57/canon.py',
        'intake/checks/2026-12-26_atala_K4_K4_K4-e_n57/run_check.sh',
        'intake/checks/2026-12-26_barnes_K5-e_K9_n80/convert.py', 'intake/checks/2026-12-26_barnes_K5-e_K9_n80/canon.py',
        'intake/checks/2026-12-26_barnes_K5-e_K9_n80/run_check.sh',
        'intake/checks/2026-12-26_barnes_K10_K5-e_n92/convert.py', 'intake/checks/2026-12-26_barnes_K10_K5-e_n92/canon.py',
        'intake/checks/2026-12-26_barnes_K10_K5-e_n92/run_check.sh',
        'intake/checks/2026-12-26_atala_C4_K4_K4_n52/convert.py', 'intake/checks/2026-12-26_atala_C4_K4_K4_n52/canon.py',
        'intake/checks/2026-12-26_atala_C4_K4_K4_n52/run_check.sh', 'intake/subgraph/book.c', 'intake/subgraph/book_count.py',
        'intake/subgraph/sat_sub.py', 'intake/subgraph/test_book.py', 'intake/subgraph/test_sat.py',
        'intake/subgraph/patterns.py', 'intake/subgraph/check_subgraph_colormat.py', 'intake/subgraph/run_mac.sh',
        'intake/subgraph/bipartite.c', 'intake/subgraph/bipartite.py', 'intake/subgraph/test_bipartite.py',
        'phase3/build_XII_XIII.py', 'phase3/controls_XII_XIII.py', 'phase3/make_XII_XIII.py', 'phase3/run_XII_XIII_mac.sh',
        'phase3/search_XII_XIII/search_sat.py']

EDITIONS = ['registration/REGISTRATION_phase1.md', 'registration/REGISTRATION_phase2.md',
            'registration/REGISTRATION_phase3.md']
PRIVATE = re.compile(r'~/')

bad = []
# every phase-3 Markdown file and top-level table, and every NOTICE in third_party/, must be in a list above, so that a
# new file is never left unchecked (a check found one missing on 8 Dec 2026)
import glob
for f in sorted(glob.glob('phase3/**/*.md', recursive=True) + glob.glob('phase3/*.csv') + glob.glob('third_party/*/NOTICE.md')):
    if f not in CRLF + PROSE and f not in EDITIONS:
        bad.append('%s: in no list of this script' % f)
for f in CRLF:
    b = open(f, 'rb').read()
    if b.count(b'\n') != b.count(b'\r\n'):
        bad.append('%s: not CRLF' % f)

for f in PROSE + EDITIONS:
    for m in PRIVATE.finditer(open(f, encoding='utf-8').read()):
        bad.append('%s: home-folder path "%s"' % (f, m.group(0)))

for f in PROSE + EDITIONS:
    if f.endswith('.md'):
        for k, line in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
            if line.startswith('|') and not line.rstrip().endswith('|'):
                bad.append('%s line %d: table row does not end with |' % (f, k))
for f in PROSE:
    t = open(f, encoding='utf-8').read()
    if '\u2014' in t:
        bad.append('%s: em dash' % f)
    t = re.sub(r'```.*?```', '', t, flags=re.S)
    t = re.sub(r'`[^`]*`', '', t)
    t = re.sub(r'https?://\S+', '', t)
    for title in TITLES:
        t = t.replace(title, '')
    for m in BRITISH.finditer(t):
        a, b = m.start(), m.end()
        while a > 0 and not t[a - 1].isspace() and t[a - 1] not in '(|,;':
            a -= 1
        while b < len(t) and not t[b].isspace() and t[b] not in ')|,;':
            b += 1
        word = t[a:b].strip('.:*"\'')
        if re.search(r'[/_]|\.(py|txt|csv|json|md|c|gz)$', word):
            continue
        bad.append('%s: "%s"' % (f, word))

texts = [(f, open(f, encoding='utf-8').read()) for f in CODE]
if '--commits' in sys.argv:
    rng = sys.argv[sys.argv.index('--commits') + 1]
    for c in subprocess.run(['git', 'rev-list', rng], capture_output=True, text=True, check=True).stdout.split():
        texts.append(('commit ' + c[:7], subprocess.run(['git', 'log', '-1', '--format=%B', c], capture_output=True,
                                                       text=True, check=True).stdout))
for f, t in texts:
    if '\u2014' in t:
        bad.append('%s: em dash' % f)
    for m in BRITISH.finditer(t):
        bad.append('%s: "%s"' % (f, t[max(0, m.start() - 10):m.end() + 10].replace('\n', ' ')))

if bad:
    print('\n'.join(bad))
    sys.exit('TEXT CHECK FAILED: %d problems' % len(bad))
print('text check passed: %d CRLF files, %d prose files, %d code files and messages' % (len(CRLF), len(PROSE), len(texts)))

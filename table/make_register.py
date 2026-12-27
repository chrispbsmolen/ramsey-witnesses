"""Write table/register.csv, table/cells.csv, table/claims.csv and table/CURRENT.md.

Inputs: the closed phase records (pinned in table/closed_inputs.csv) and the open intake (table/intake.csv).
Run from anywhere: python3 table/make_register.py
"""
import os, sys, csv, gzip, hashlib, collections, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import verify_ramsey as V


def key(s):
    parts = s.split(',')
    if all(x.strip().isdigit() for x in parts):
        return ','.join(map(str, sorted(int(x) for x in parts)))
    return ','.join(sorted(x.strip() for x in parts))   # a cell of named graphs (intake Amendment 1)


def rd(f):
    with open(f, newline='') as h:
        return list(csv.DictReader(h))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def write_csv(path, cols, rows):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\r\n')
        w.writeheader()
        w.writerows(rows)


for p in rd('table/closed_inputs.csv'):
    if sha(p['path']) != p['sha256']:
        raise SystemExit('closed input changed: %s. A closed record changes only with an entry in CORRECTIONS.md '
                         'and a new pin in table/closed_inputs.csv in the same commit.' % p['path'])

ORIGINS = {'third party: public file', 'third party: sent by the author', 'third party: printed, transcribed here',
           'built here from a published construction', 'found here by search'}
CHECKS = {'two checkers, every color', 'two checkers, symmetry-reduced', 'two checkers and a cited theorem',
          'one checker, every color', 'one checker, some colors', 'not completed', 'not checked', 'failed'}
DECISIONS = {'pending', 'accepted', 'failed', 'noted', 'withdrawn'}
BASES = {'in the survey table', "implied by the survey's own items", 'above the survey table',
         'not in the survey'}   # 'not in the survey': registration/REGISTRATION_intake.md, Amendment 4
WITNESS_CHECKS = {'two checkers, every color', 'two checkers, symmetry-reduced', 'two checkers and a cited theorem',
                  'one checker, every color'}

COLS = ['witness_id', 'cell', 'colors', 'n', 'n_measured_here', 'bound_from_witness', 'claimed_bound', 'origin', 'file_credit',
        'public_date', 'construction_credit', 'ai_tools_used', 'bound_credit', 'survey_basis', 'license', 'held', 'file', 'url',
        'sha256', 'canonical_hash', 'checks', 'check_scope', 'check_date', 'check_record', 'label_in_phase',
        'registration', 'entered_on', 'decision', 'record_of', 'notes']


def n_of(fmt, path):
    if fmt == 'lengths':
        with gzip.open(path, 'rt') as f:
            return int(f.readline().split()[0])
    if fmt == 'g6':
        line = V.g6_lines(path)[0]
        b = line[0] - 63
        return b if b < 63 else (line[1] - 63) * 4096 + (line[2] - 63) * 64 + (line[3] - 63)
    with gzip.open(path, 'rt') if path.endswith('.gz') else open(path) as f:
        return sum(1 for l in f if l.strip())


cov1 = {key(c['parameters']): c for c in rd('results/coverage.csv')}
cov2 = {key(c['cell']): c for c in rd('phase2/coverage.csv')}
src = {s['source']: s for s in rd('sources/sources.csv')}
# a credit shown differently from the closed record's name (table/credits_shown.csv, each with its CORRECTIONS.md entry).
# The closed record itself is not rewritten
for x in rd('table/credits_shown.csv'):
    src[x['source']] = dict(src[x['source']], name=x['credit_shown'])
claims1 = {(key(c['parameters']), c['source']): c['where_claimed'] for c in rd('sources/claims.csv')}
cross = {l.split(':')[0] for l in open('results/crosscheck_output.txt') if ': n = ' in l}
RUN_DATE = {'cloud': '2026-11-03', 'cloud_constructions': '2026-11-03', 'repo': '2026-11-04'}

reg = []


# Cells outside the classical table that intake rows name (registration/REGISTRATION_intake.md, Amendment 1), with the
# survey's lower bound and its reference: DS1 rev. 18, Table XIII p.62 (k = 6, m = 4: 34 and 38) and the list on p.63
# ("34 <= R6(C4) <= 38 [Ex22] [Boza8]"), the text bound of 6.5(c) p.68 ("55 <= R(K4,K4,K4-e) <= 94 [Ea1] [LidP]") and
# the text bound of 6.3.3(a) p.64 and 6.5(d) p.68 ("52 <= R(C4,K4,K4) <= 66 [XSR1] [BoRa]"), each
# a single numeric lower bound in the text within registration/REGISTRATION_phase3.md, Scope, and Table IIIa p.16
# (row K9, column K5-e: 75 and 169, references p.17: Ea1 and BZ3).
OTHER_CELLS = {'C4,C4,C4,C4,C4,C4': dict(survey_lower='34', lower_ref='Ex22', survey_table_of_lower='XIII', status=''),
               'K4,K4,K4-e': dict(survey_lower='55', lower_ref='Ea1', survey_table_of_lower='text', status=''),
               'C4,K4,K4': dict(survey_lower='52', lower_ref='XSR1', survey_table_of_lower='text', status=''),
               'K5-e,K9': dict(survey_lower='75', lower_ref='Ea1', survey_table_of_lower='IIIa', status=''),
               # R_5(K2,3): the survey states no lower bound (intake Amendment 4); 34 follows from its 6.6(b) at k = 4 [ChGra1, LaMu] (row notes)
               'K2x3,K2x3,K2x3,K2x3,K2x3': dict(survey_lower='', lower_ref='', survey_table_of_lower='', status=''),
               # R(K10,K5-e): the survey states no lower bound (intake Amendment 4; Table IIIa p.16 gives only the upper
               # bound 233 [BZ3]); 92 follows from R(4,10) >= 92 [HaKr1] since K5-e contains K4 (row notes)
               'K10,K5-e': dict(survey_lower='', lower_ref='', survey_table_of_lower='', status='')}


def survey_cell(cell):
    return cov1.get(cell) or OTHER_CELLS.get(cell)


def survey_lower(cell):
    c = survey_cell(cell)
    return int(c['survey_lower']) if c and c['survey_lower'] else None


def add(r):
    out = {c: '' for c in COLS}
    out.update(r)
    out['cell'] = key(out['cell'])
    out['colors'] = str(len(out['cell'].split(',')))
    if out['n']:
        out['bound_from_witness'] = str(int(out['n']) + 1)
    c = survey_cell(out['cell'])
    out['bound_credit'] = c['lower_ref'] if c else ''
    lo = survey_lower(out['cell'])
    if not out['survey_basis'] and out['bound_from_witness'] and lo is not None and out['checks'] in WITNESS_CHECKS:
        out['survey_basis'] = 'in the survey table' if int(out['bound_from_witness']) <= lo else 'above the survey table'
    reg.append(out)


P1 = {'PASS': 'one checker, every color', 'PARTIAL': 'one checker, some colors', 'NOT_COMPLETED': 'not completed',
      'NOT_CHECKED': 'not checked', 'FAIL': 'failed'}
for l in rd('results/ledger.csv'):
    chk = P1[l['verdict']]
    if l['verdict'] == 'PASS' and l['id'] in cross:
        chk = 'two checkers, every color'
    dates = sorted({RUN_DATE[r] for r in l['runs'].split(';') if r in RUN_DATE})
    stored = l['committed'] == 'yes'
    add(dict(witness_id='p1:' + l['id'], cell=l['parameters'], n=l['n'], n_measured_here='',
             origin='built here from a published construction' if l['source'] == 'constructed_here'
             else 'third party: public file',
             file_credit=src[l['source']]['name'], public_date='not recorded in phase 1',
             license=src[l['source']]['license found'], held='stored' if stored else 'linked',
             file=l['file'] if stored else '', url=l['url'], sha256=l['sha256'],
             checks=chk, check_scope=l['checked'], check_date=' and '.join(dates),
             check_record='results/ledger.csv, results/VERIFICATION.md',
             label_in_phase='phase 1: ' + l['verdict'], registration='registration/REGISTRATION_phase1.md',
             entered_on='2026-11-04', decision='accepted' if chk in WITNESS_CHECKS else '',
             record_of='results/ledger.csv', notes=claims1.get((key(l['parameters']), l['source']), '')))

ent = {e['file']: e['entered_on'] for e in rd('table/phase2_entered.csv')}
man = {m['file']: m for m in rd('phase2/witnesses/manifest.csv')}
P2 = {'computer': 'two checkers, every color', 'symmetry': 'two checkers, symmetry-reduced',
      'proof': 'two checkers and a cited theorem', 'search': 'two checkers, every color'}


def origin2(c):
    if c.get('group') == 'search':
        return 'found here by search'
    lic = c['license']
    if lic.startswith('sent by the author'):
        return 'third party: sent by the author'
    if lic.startswith('built here'):
        return 'built here from a published construction'
    if 'transcribed' in lic:
        return 'third party: printed, transcribed here'
    return 'third party: public file'


def reg2(c):
    if c.get('group') == 'search':
        return 'registration/REGISTRATION_phase2.md, Amendment %s' % ('6' if key(c['cell']) == '3,3,3,7' else '2')
    return 'registration/REGISTRATION_phase2.md'


for c in rd('phase2/coverage.csv'):
    if not c['witness']:
        continue
    m = man[c['witness']]
    add(dict(witness_id='p2:' + os.path.basename(c['witness']), cell=c['cell'], n=c['n'],
             n_measured_here=str(n_of(m['format'], c['witness'])), origin=origin2(c), file_credit=m['credit'],
             public_date='not recorded in phase 2', license=c['license'], held='stored', file=c['witness'],
             url=c['url'], sha256=c['sha256_file'], checks=P2[c['group']], check_scope=c['checks'],
             check_record='phase2/CHECKS.md', label_in_phase='phase 2: ' + c['label'], registration=reg2(c),
             entered_on=ent[c['witness']], decision='accepted', record_of='phase2/coverage.csv', notes=c['notes']))
for c in rd('phase2/above_survey.csv'):
    m = man[c['witness']]
    add(dict(witness_id='p2:' + os.path.basename(c['witness']), cell=c['cell'], n=c['n'],
             n_measured_here=str(n_of(m['format'], c['witness'])), origin=origin2(c), file_credit=m['credit'],
             public_date='not recorded in phase 2', survey_basis="implied by the survey's own items",
             license=c['license'], held='stored', file=c['witness'], url=c['url'], sha256=c['sha256_file'],
             checks='two checkers, every color', check_scope=c['checks'], check_record='phase2/CHECKS.md',
             label_in_phase='phase 2: ' + c['label'], registration='registration/REGISTRATION_phase2.md, Amendment 8',
             entered_on=ent[c['witness']], decision='accepted', record_of='phase2/above_survey.csv',
             notes=c['notes']))

intake = rd('table/intake.csv')
for i in intake:
    if i['decision'] not in DECISIONS:
        raise SystemExit('intake %s: decision %r is not one of %s' % (i['intake_id'], i['decision'], sorted(DECISIONS)))
    if i['decision'] == 'noted':
        continue
    if i['decision'] == 'accepted':
        if not i['sha256'] or not (i['file'] or i['url']) or i['checks'] not in WITNESS_CHECKS or not i['check_record']:
            raise SystemExit('intake %s: accepted needs a SHA-256, a file or URL, a check record and a passing check'
                             % i['intake_id'])
        if i['file'] and sha(i['file']) != i['sha256']:
            raise SystemExit('intake %s: file does not match its SHA-256' % i['intake_id'])
    n_here = str(n_of(i['format'], i['file'])) if i['file'] else ''
    if n_here and n_here != i['n']:
        raise SystemExit('intake %s: n is %s in the row and %s in the file' % (i['intake_id'], i['n'], n_here))
    add(dict(witness_id='in:' + i['intake_id'], cell=i['cell'], n=i['n'], n_measured_here=n_here,
             claimed_bound=i['claimed_bound'], origin=i['origin'], file_credit=i['file_credit'], public_date=i['public_date'],
             construction_credit=i['construction_credit'], survey_basis=i['survey_basis'], license=i['license'],
             held=i['held'], file=i['file'], url=i['url'], sha256=i['sha256'], canonical_hash=i['canonical_hash'],
             checks=i['checks'], check_scope=i['check_scope'], check_date=i['checked_on'],
             check_record=i['check_record'], registration='registration/REGISTRATION_intake.md',
             entered_on=i['decision_on'] or i['received_on'], decision=i['decision'],
             record_of='table/intake.csv', notes=i['notes']))

# AI tools used: Yes, Unclear or No as the credited authors say (table/ai_tools.csv names the row, or the
# start of its witness_id, and where they say it). Blank where the source does not say
AI = rd('table/ai_tools.csv')
def ai_match(wid, a):
    return any(wid == k or (k.endswith('*') and wid.startswith(k[:-1])) for k in a['witness_ids'].split(';'))
for a in AI:
    if a['ai_tools_used'] not in ('Yes', 'Unclear', 'No'):
        raise SystemExit('table/ai_tools.csv: %s: the answer is not Yes, Unclear or No' % a['witness_ids'])
    for k in a['witness_ids'].split(';'):
        if not any(ai_match(r['witness_id'], dict(a, witness_ids=k)) for r in reg):
            raise SystemExit('table/ai_tools.csv: %s matches no row' % k)
for r in reg:
    hit = [a for a in AI if ai_match(r['witness_id'], a)]
    if len(hit) > 1:
        raise SystemExit('table/ai_tools.csv: %s is matched by more than one row' % r['witness_id'])
    r['ai_tools_used'] = hit[0]['ai_tools_used'] if hit else ''

for r in reg:
    for col, allowed in (('origin', ORIGINS), ('checks', CHECKS), ('survey_basis', BASES)):
        if r[col] and r[col] not in allowed:
            raise SystemExit('%s: %s %r is not one of %s' % (r['witness_id'], col, r[col], sorted(allowed)))
    if r['n_measured_here'] and r['n_measured_here'] != r['n']:
        raise SystemExit('%s: n is %s in the record and %s in the file' % (r['witness_id'], r['n'], r['n_measured_here']))
write_csv('table/register.csv', COLS, reg)


def is_witness(r):
    return r['decision'] == 'accepted' and r['checks'] in WITNESS_CHECKS and r['n'] and r['sha256']


CLAIM_COLS = ['intake_id', 'cell', 'claimed_bound', 'claimed_by', 'where_claimed', 'public_date', 'received_on',
              'why_not_checked', 'source_line', 'notes']
claims = [{c: i.get(c, '') for c in CLAIM_COLS} for i in intake if i['decision'] == 'noted']
for c, i in zip(claims, [i for i in intake if i['decision'] == 'noted']):
    c['cell'] = key(i['cell'])
    c['claimed_by'] = i['file_credit']
write_csv('table/claims.csv', CLAIM_COLS, claims)

by = collections.defaultdict(list)
for r in reg:
    by[r['cell']].append(r)
cells = []
allcells = list(cov1) + sorted({r['cell'] for r in reg} - set(cov1))
for k in allcells:
    c = survey_cell(k) or {}
    lo = survey_lower(k)
    ws = [r for r in by[k] if is_witness(r)]
    # at the same n and checks, a witness not found by search (such as a published coloring) comes before one found
    # here by search
    # (registration/REGISTRATION_phase2.md, Amendment 2), and then the one entered first
    best = max(ws, key=lambda r: (int(r['n']), r['checks'].startswith('two'), r['origin'] != 'found here by search',
                                  [-ord(x) for x in r['entered_on']]), default=None)
    at = [r for r in ws if lo is not None and int(r['bound_from_witness']) >= lo]
    if lo is None:
        now = 'no survey value'
    elif any(r['checks'].startswith('two') for r in at):
        now = 'survey value: witness checked by two checkers'
    elif at:
        now = 'survey value: witness checked by one checker'
    else:
        now = 'survey value: no checked witness'
    cells.append(dict(cell=k, survey_lower=c.get('survey_lower', ''), survey_ref=c.get('lower_ref', ''),
                      survey_tables=c.get('survey_table_of_lower', ''), status_4_nov=c.get('status', ''),
                      label_phase2=cov2[k]['label'] if k in cov2 else '', status_now=now,
                      best_bound=best['bound_from_witness'] if best else '',
                      best_witness=best['witness_id'] if best else '', best_origin=best['origin'] if best else '',
                      best_file_credit=best['file_credit'] if best else '',
                      best_ai_tools_used=best['ai_tools_used'] if best else '', best_checks=best['checks'] if best else '',
                      above_survey='yes' if best and lo is not None and int(best['bound_from_witness']) > lo else '',
                      witnesses=str(len(ws)),
                      same_bound=';'.join(r['witness_id'] for r in ws if best and r is not best
                                          and r['bound_from_witness'] == best['bound_from_witness']),
                      received_not_counted=';'.join(r['witness_id'] for r in by[k]
                                                    if r['record_of'] == 'table/intake.csv' and not is_witness(r)),
                      claims=';'.join(x['intake_id'] for x in claims if x['cell'] == k)))
write_csv('table/cells.csv', list(cells[0]), cells)


def R(p):
    # a name with x for a comma (K2x3, intake Amendment 4) is shown with the comma, and then the names with ', '
    q = re.sub(r'\bK(\d+)x(\d+)\b', r'K\1,\2', p)
    return 'R(%s)' % (q if q == p else ', '.join(re.sub(r'K(\d+)x(\d+)', r'K\1,\2', x) for x in p.split(',')))


byid = {r['witness_id']: r for r in reg}
out = ['# Current table', '',
       'Written by `table/make_register.py` from `table/register.csv` and `table/cells.csv`. The columns are '
       'described in `table/COLUMNS.md`, and the rules for new witnesses in `registration/REGISTRATION_intake.md`. '
       'Survey: revision 18 (24 April 2026).', '',
       'The five `phase3/coverage*.csv` files (the survey\'s Tables IIIa to X, XII and XIII) are not read for this '
       'page. One cell of Table XIII, R(C4,C4,C4,C4,C4,C4), is a cell of `table/cells.csv` and is on this page. The '
       'section "Current table" of `README.md` counts the rows of those five files, table by table.', '',
       'AI tools used: Yes where the credited authors say that they used AI tools in the work that found the result. '
       'Unclear where they say they used AI tools but not whether for that work. Blank where they do not say so. A file '
       'built here from a published construction, or typed in from a printed paper, has the answer of the published '
       'work, and the four files found here by search say Yes. `table/ai_tools.csv` says where each answer was given.', '',
       '## Checked witnesses above the survey\'s table', '',
       '| number | survey [ref] | bound from the witness | file credit | AI tools used | origin | checks | survey basis | entered |',
       '|---|---|---|---|---|---|---|---|---|']
for c in cells:
    if c['above_survey']:
        b = byid[c['best_witness']]
        out.append('| %s | %s [%s] | %s | %s | %s | %s | %s | %s | %s |' % (
            R(c['cell']), c['survey_lower'], c['survey_ref'], c['best_bound'], b['file_credit'], b['ai_tools_used'], b['origin'],
            b['checks'], b['survey_basis'], b['entered_on']))
out += ['', '## Checked witnesses for cells the survey gives no lower bound', '',
        '| number | bound from the witness | file credit | AI tools used | origin | checks | entered |', '|---|---|---|---|---|---|---|']
for c in cells:
    if c['status_now'] == 'no survey value' and c['best_witness']:
        b = byid[c['best_witness']]
        out.append('| %s | %s | %s | %s | %s | %s | %s |' % (R(c['cell']), c['best_bound'], b['file_credit'], b['ai_tools_used'], b['origin'],
                                                    b['checks'], b['entered_on']))
out += ['', '## Survey values with no checked witness', '',
        '| number | survey [ref] | status on 4 November | phase-2 label |', '|---|---|---|---|']
for c in cells:
    if c['status_now'] == 'survey value: no checked witness':
        out.append('| %s | %s [%s] | %s | %s |' % (R(c['cell']), c['survey_lower'], c['survey_ref'],
                                                  c['status_4_nov'], c['label_phase2']))
out += ['', '## Received, not counted', '', '| number | witness | bound the file would give, or the bound claimed | decision | checks |', '|---|---|---|---|---|']
for r in reg:
    if r['record_of'] == 'table/intake.csv' and not is_witness(r):
        out.append('| %s | `%s` | %s | %s | %s |' % (R(r['cell']), r['witness_id'], r['bound_from_witness'] or r['claimed_bound'],
                                                     r['decision'], r['checks']))
if out[-1] == '|---|---|---|---|---|':
    out.append('| none | | | | |')
out += ['', '## Claims with no file checked here', '', '| number | claimed | by | where | why not checked |',
        '|---|---|---|---|---|']
for c in claims:
    out.append('| %s | %s | %s | %s | %s |' % (R(c['cell']), c['claimed_bound'], c['claimed_by'], c['where_claimed'],
                                              c['why_not_checked']))
if out[-1] == '|---|---|---|---|---|':
    out.append('| none | | | | |')
assert sum(1 for l in out if l.startswith('| R(C4,C4,C4,C4,C4,C4) |')) == 1
open('table/CURRENT.md', 'w').write('\n'.join(out) + '\n')
print(len(reg), 'register rows,', len(cells), 'cells,', len(claims), 'claims')

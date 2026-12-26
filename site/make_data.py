"""Writes data.json for the site from table/cells.csv, table/register.csv, results/coverage.csv and phase3/coverage*.csv.
Run from the repository root: python3 site/make_data.py docs/data.json TAG COMMIT"""
import csv
import re, glob, json, subprocess, sys
OUT, TAG, COMMIT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = 'https://github.com/chrispbsmolen/ramsey-witnesses'
blob = lambda p: '%s/blob/%s/%s' % (REPO, TAG, p) if p else ''
tree = lambda p: '%s/tree/%s/%s' % (REPO, TAG, p) if p else ''
# a link only to a path that exists at the tag; anything else is shown as the text the CSV holds
at_tag = lambda p: bool(p) and subprocess.run(['git', 'cat-file', '-e', '%s:%s' % (TAG, p)], capture_output=True).returncode == 0
# which survey tables list each cell, and what another table prints when it differs (results/coverage.csv);
# table/cells.csv keeps only the table that gives the survey lower bound
cov = {r['parameters']: r for r in csv.DictReader(open('results/coverage.csv', newline=''))}
reg = {r['witness_id']: r for r in csv.DictReader(open('table/register.csv', newline=''))}
# where the authors say an AI tool was used (table/ai_tools.csv), for the link beside Yes
ait = list(csv.DictReader(open('table/ai_tools.csv', newline='')))
aiu = lambda w: next((a['url'] for a in ait if any(w['witness_id'] == k or (k.endswith('*') and w['witness_id'].startswith(k[:-1]))
                                                     for k in a['witness_ids'].split(';'))), '')
# the paper behind a witness file, where its authors asked for it to be shown beside the file (table/papers.csv)
pap = list(csv.DictReader(open('table/papers.csv', newline='')))
ppr = lambda w: next((a for a in pap if any(w['witness_id'] == k or (k.endswith('*') and w['witness_id'].startswith(k[:-1]))
                                            for k in a['witness_ids'].split(';'))), None)
ST = {'survey value: witness checked by two checkers': 'two', 'survey value: witness checked by one checker': 'one',
      'survey value: no checked witness': 'none', 'no survey value': 'nosurvey'}
rows = []
for r in csv.DictReader(open('table/cells.csv', newline='')):
    p = [re.sub(r'^K(\d+)x(\d+)$', r'K\1,\2', x) for x in r['cell'].split(',')]   # intake Amendment 4
    c = cov.get(r['cell'], {})
    t = c.get('survey_tables') or r['survey_tables'] or 'other'
    w = reg.get(r['best_witness'])
    f = ''
    if w: f = (blob(w['file']) if at_tag(w['file']) else '') if w['held'] == 'stored' and w['file'] else w['url']
    rec = w['check_record'].split(',')[0].strip() if w else ''
    pp = ppr(w) if w else None
    rows.append(dict(f='c', t=t, p=p, n='R(' + ', '.join(p) + ')', sv=r['survey_lower'], ref=r['survey_ref'],
        lab=r['status_now'], s=ST.get(r['status_now'], 'none'), b=r['best_bound'], up=r['above_survey'] == 'yes',
        cr=r['best_file_credit'], ai=w['ai_tools_used'] if w else '', aiu=aiu(w) if w and w['ai_tools_used'] else '',
        o=r['best_origin'], ck=r['best_checks'], file=f,
        fn=(w['file'] or w['url'].rsplit('/', 1)[-1]) if w else '', rec=rec,
        recu=(blob(rec) if '.' in rec.rsplit('/', 1)[-1] else tree(rec)) if at_tag(rec) else '',
        lic=w['license'] if w else '', pp=pp['reference'] if pp else '', ppu=pp['url'] if pp else '', nw=r['witnesses'], lt=r['survey_tables'], ot=c.get('other_table_values', '')))
for fn in sorted(glob.glob('phase3/coverage*.csv')):
    for r in csv.DictReader(open(fn, newline='')):
        lab = r['label']
        s = {'VERIFIED': 'ver', 'CITED': 'cited', 'CONJECTURE': 'conj'}.get(lab, 'same' if lab.startswith('SAME AS') else 'none')
        p = [r['G'], r['H']] if 'G' in r else r['cycles'].split(',')
        b = str(int(r['n']) + 1) if lab == 'VERIFIED' and r['n'] else ''
        rec = r['check_record']
        rows.append(dict(f='p', t=r['table'], p=p, n='R(' + ', '.join(p) + ')', sv=r['survey_value'], sk=r['survey_kind'],
            ref=r['survey_ref'], lab=lab, s=s, b=b, up=False, cr=r['file_credit'], o=r['construction'], src=r['source'],
            ck=r['checks'], file=blob(r['witness']) if at_tag(r['witness']) else '', fn=r['witness'], rec=rec,
            recu=tree(rec) if at_tag(rec) else '', nt=r['notes']))
json.dump(dict(tag=TAG, commit=COMMIT, rows=rows), open(OUT, 'w'), separators=(',', ':'), ensure_ascii=False)
print(len(rows), 'rows')

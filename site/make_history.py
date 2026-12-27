"""Writes history.json for the site: every tagged edition (tags table-*) of the repository, what changed in each
compared with the edition before it, and each row's history. Read from git, from table/cells.csv and the
phase3/coverage*.csv files at each tag. Run from the repository root: python3 site/make_history.py docs/history.json"""
import csv, io, json, re, subprocess, sys
from upper_only import UPPER_ONLY   # cells a table of the survey prints with an upper bound only
OUT = sys.argv[1]
git = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout
MONTHS = 'January February March April May June July August September October November December'.split()
def tagdate(t):
    y, m, d, x = re.match(r'table-(\d{4})-(\d\d)-(\d\d)(.*)$', t).groups()
    # a later release of the same day: suffix b or -2 is the second, c or -3 the third
    nth = {'': '', 'b': 'second', '-2': 'second', 'c': 'third', '-3': 'third'}[x]
    return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y) + (', ' + nth + ' edition' if nth else ''), '%s-%s-%s' % (y, m, d)
def read(tag, path):
    try: return list(csv.DictReader(io.StringIO(git('show', '%s:%s' % (tag, path)))))
    except subprocess.CalledProcessError: return None
k = lambda s: re.sub(r'\s+', '', s).lower()
def state(tag):
    S = {}
    files = [f for f in git('ls-tree', '--name-only', tag, 'phase3/').split() if re.match(r'phase3/coverage.*\.csv$', f)]
    # the survey's order of the graphs for a cell that is also a cell of a phase-3 table, as site/make_data.py shows it
    p3o = {}
    for f in files:
        for r in read(tag, f) or []:
            if 'G' in r: p3o.setdefault((r['table'], tuple(sorted([r['G'], r['H']]))), [r['G'], r['H']])
    for r in read(tag, 'table/cells.csv') or []:
        p = [re.sub(r'^K(\d+)x(\d+)$', r'K\1,\2', x) for x in r['cell'].split(',')]   # intake Amendment 4
        t = r.get('survey_tables', '') or UPPER_ONLY.get(r['cell'], '')
        p = p3o.get((t, tuple(sorted(p))), p)
        S['c|' + k(','.join(p))] = dict(n='R(' + ', '.join(p) + ')', t=t, status=r.get('status_now', ''),
            bound=r.get('best_bound', ''), witness=r.get('best_witness', ''), credit=r.get('best_file_credit', ''), checks=r.get('best_checks', ''),
            row=dict(r), cols={'status_now', 'best_bound', 'best_witness', 'best_file_credit'})
    for f in files:
        for r in read(tag, f) or []:
            p = [r['G'], r['H']] if 'G' in r else r['cycles'].split(',')
            n = r.get('n', '')
            key = 'p|' + r['table'] + '|' + k(','.join(p)); j = 2
            while key in S: key = key.split('#')[0] + '#' + str(j); j += 1
            S[key] = dict(n='R(' + ', '.join(p) + ')', t=r['table'], status=r.get('label', ''),
                bound=str(int(n) + 1) if r.get('label') == 'VERIFIED' and n else '', witness=r.get('witness', ''),
                credit=r.get('file_credit', ''), checks=r.get('checks', ''), row=dict(r), cols={'label', 'n', 'witness', 'file_credit'})
    # a row of table/cells.csv that passes phase 3's own witness for the same cell of the same table takes that cell's
    # key, as site/make_data.py shows it in the cell's place, so the cell's history runs on (bound raised, and so on)
    for key in [x for x in S if x.startswith('c|')]:
        v = S[key]; pk = 'p|' + v['t'] + '|' + key[2:]
        o = S.get(pk)
        if o and o['status'] == 'VERIFIED' and o['bound'].isdigit() and v['bound'].isdigit() and int(v['bound']) > int(o['bound']):
            S[pk] = S.pop(key)
    return S
tags = sorted(t for t in git('tag').split() if t.startswith('table-'))
corr = [(m.group(1), m.group(1)) for m in re.finditer(r'^## (\d+ \w+ \d{4})', git('show', tags[-1] + ':CORRECTIONS.md'), re.M)]
def iso(s):
    d, m, y = s.split(); return '%s-%02d-%02d' % (y, MONTHS.index(m) + 1, int(d))
eds, rows, prev = [], {}, None
for t in tags:
    S = state(t); name, d = tagdate(t)
    ch = []
    for key, v in S.items():
        o = prev.get(key) if prev is not None else None
        ev = []
        if prev is None: pass
        elif o is None: ev.append(('added', 'row added, status "' + v['status'] + '"' + (', bound ' + v['bound'] if v['bound'] else '')))
        else:
            if o['bound'] != v['bound']:
                up = o['bound'].isdigit() and v['bound'].isdigit() and int(v['bound']) > int(o['bound'])
                ev.append(('bound', ('bound raised from ' if up else 'bound changed from ') + (o['bound'] or 'none') + ' to ' + (v['bound'] or 'none')))
            if o['status'] != v['status']: ev.append(('status', 'status changed from "' + (o['status'] or 'none') + '" to "' + v['status'] + '"'))
            if o['witness'] != v['witness'] and o['bound'] == v['bound']: ev.append(('witness', 'witness file changed'))
            if o['credit'] != v['credit']: ev.append(('credit', 'credit changed to "' + v['credit'] + '"'))
            other = sorted(c for c in v['row'] if c in o['row'] and c not in v['cols'] and o['row'][c] != v['row'][c])
            if other: ev.append(('other', 'other columns of its record changed: ' + ', '.join(other)))
        for kind, text in ev:
            ch.append(dict(key=key, n=v['n'], t=v['t'], kind=kind, text=text))
            rows.setdefault(key, []).append(dict(tag=t, date=name, text=text))
    if prev is not None:
        for key in prev:
            if key not in S:
                ch.append(dict(key=key, n=prev[key]['n'], t=prev[key]['t'], kind='removed', text='row removed'))
                rows.setdefault(key, []).append(dict(tag=t, date=name, text='row removed'))
    eds.append(dict(tag=t, date=name, iso=d, commit=git('rev-list', '-n1', t).strip(), rows=len(S), first=prev is None, changes=ch, corrections=[]))
    for key in S: rows.setdefault(key, [])
    prev = S
# a CORRECTIONS.md section goes with the first edition whose own CORRECTIONS.md has it, so that of two editions of one
# date the section goes with the one that brought it (dates alone put it on the earlier one, found on 19 Dec 2026)
def heads(tag):
    try: return set(re.findall(r'^## (\d+ \w+ \d{4})', git('show', tag + ':CORRECTIONS.md'), re.M))
    except subprocess.CalledProcessError: return set()
H = {e['tag']: heads(e['tag']) for e in eds}
for c, _ in corr:
    for e in eds:
        if c in H[e['tag']]: e['corrections'].append(c); break
json.dump(dict(first=tags[0], editions=eds, rows=rows), open(OUT, 'w'), separators=(',', ':'), ensure_ascii=False)
for e in eds: print(e['tag'], e['rows'], 'rows', len(e['changes']), 'changes', e['corrections'])

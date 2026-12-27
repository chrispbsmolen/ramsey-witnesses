/* Shared by every version: loads data.json (made by make_data.py from the repository's CSV files) and writes a row's record. */
const RW = {};
RW.esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
RW.order = ['Ia','IIa','IIb','IIc','IIa/Ia','IIc/Ia','IIIa','IIIb','IVa','IVb','IVc','Va','Vb','VI','VII','VIII','IXa','IXb','X','XIa','XIb','XII','XIII','text','other'];
RW.tname = t => t === 'text' ? 'Survey text' : t === 'other' ? 'Not in a table' : 'Table ' + t;
/* lv orders the kinds: 1 two checkers or VERIFIED, 2 two checkers and a cited theorem, 3 one checker, 4 cited or conjecture, 5 no checked witness, 0 a row that repeats another, 6 no survey value */
RW.kind = r => r.s === 'two' && r.ck === 'two checkers and a cited theorem' ? 'thm' : r.s;
RW.K = {
  two: {lv: 1, short: 'Two checkers'}, ver: {lv: 1, short: 'Two checkers (VERIFIED)'},
  thm: {lv: 2, short: 'Two checkers and a cited theorem'}, one: {lv: 3, short: 'One checker'},
  cited: {lv: 4, short: 'Survey bound, no file checked here'}, conj: {lv: 4, short: 'Conjecture in the survey, no file checked here'}, none: {lv: 5, short: 'No checked witness for the survey value'},
  same: {lv: 0, short: 'Same as another row'}, nosurvey: {lv: 6, short: 'No survey value'}
};
// The data's label, except the two the repository writes as codes (CITED, CONJECTURE), which are named in words.
RW.lab = r => (r.s === 'cited' || r.s === 'conj') ? RW.K[r.s].short : r.lab;
RW.key = s => String(s).toLowerCase().replace(/^\s*r\s*[_(]?\s*/, '').replace(/[()\s]+/g, ',').replace(/,+/g, ',').replace(/^,|,$/g, '');
RW.slug = r => (r.t + '-' + r.p.join('-')).replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '');
RW.load = async (onProgress) => {
  const res = await fetch('data.json');
  if (!res.ok) throw new Error('data.json could not be fetched, HTTP ' + res.status);
  const reader = res.body.getReader(); let got = 0; const parts = [];
  for (;;) { const {done, value} = await reader.read(); if (done) break; parts.push(value); got += value.length; onProgress && onProgress(got); }
  const d = JSON.parse(new TextDecoder().decode(await new Blob(parts).arrayBuffer()));
  const seen = {};
  d.rows.forEach((r, i) => { r.i = i; r.k = RW.kind(r); r.key = RW.key(r.p.join(',')); let s = RW.slug(r); if (seen[s]) s += '-' + i; seen[s] = 1; r.id = s; });
  return d;
};
/* a Ramsey number does not depend on the order of its graphs: R(G,H) = R(H,G), so R(K5-e,K9) finds R(K9, K5-e).
   The query is read as graph names: a name such as K2,3 or K1,41 (a letter part ending in digits, then a comma and
   digits) is one name, as the rows write it; a row is matched by its own list of names (r.p) */
RW.names = k => k.split(',').reduce((a, x) => { const l = a[a.length - 1]; if (l !== undefined && /^\d+$/.test(x) && /^[a-z].*\d$/.test(l) && !/,/.test(l)) a[a.length - 1] = l + ',' + x; else a.push(x); return a; }, []);
RW.same = (r, k) => { if (r.key === k) return true; const a = r.p.map(x => RW.key(x)).sort().join('|'), b = RW.names(k).sort().join('|'); return a === b; };
RW.find = (rows, q) => {
  const k = RW.key(q); if (!k) return [];
  const exact = rows.filter(r => RW.same(r, k)), pre = rows.filter(r => !RW.same(r, k) && r.key.startsWith(k));
  return exact.concat(pre);
};
RW.cmd = r => {
  if (r.f !== 'c' || !r.file.includes('/blob/') || !r.p.every(x => /^\d+$/.test(x))) return '';
  const fn = r.fn, a = r.p.join(',');
  if (/\.g6$/.test(fn)) return 'python3 verify_ramsey.py g6 ' + fn + ' ' + a;
  if (/\.colormat$/.test(fn)) return 'python3 verify_ramsey.py colormat ' + fn + ' ' + a;
  return '';
};
RW.rec = (r, repo) => {
  const e = RW.esc, L = [];
  const add = (k, v) => { if (v) L.push('<dt>' + k + '</dt><dd>' + v + '</dd>'); };
  const kind = { exact: ' (exact value)', bounds: ' (the survey gives a range, this is its lower end)', conjecture: ' (conjecture)' }[r.sk] || '';
  const sv = r.sv ? e(r.sv) + kind + (r.ref ? ', reference ' + e(r.ref) : '') : 'none printed';
  add(r.f === 'c' || r.sk === 'bounds' || r.sk === 'lower bound' ? 'Survey lower bound' : 'Survey value', sv);
  const ot = (r.ot || '').match(/^(\S+) lists (.+)$/);
  add('Survey tables', r.f === 'c' && r.t.includes('/') ? e(r.t) + ', as written in results/coverage.csv' + (ot ? '. The lower bound above is from Table ' + e(r.lt) + '. ' + (ot[1] === 'text' ? 'The survey\'s text gives ' : 'Table ' + e(ot[1]) + ' prints ') + e(ot[2]) : '') : r.f === 'c' && (!r.t || r.t === 'other') ? 'none given in results/coverage.csv or table/cells.csv' : '');
  add('Status here', e(RW.lab(r)));
  add('Bound from the witness', r.b ? e(r.b) + (r.up ? ', above the survey value' : '') : '');
  add('Witness file', r.file ? '<a href="' + e(r.file) + '">' + e(r.fn || r.file) + '</a>' : e(r.fn));
  add('Paper', r.pp ? (r.ppu ? '<a href="' + e(r.ppu) + '">' + e(r.pp) + '</a>' : e(r.pp)) : '');
  add('Credit', e(r.cr));
  add('AI tools used', r.ai ? e(r.ai) + (r.aiu ? ' (<a href="' + e(r.aiu) + '">where this is said</a>)' : '') : '');
  add(r.f === 'c' ? 'Origin' : 'Construction', e(r.o));
  add('Checks', e(r.ck));
  add('Check record', r.recu ? '<a href="' + e(r.recu) + '">' + e(r.rec) + '</a>' : '');
  add('License', e(r.lic));
  add('Source', e(r.src));
  add('Notes', e(r.nt));
  const c = RW.cmd(r);
  return '<dl>' + L.join('') + '</dl>' + (c ? '<p class="cmdh">Check it yourself, from a clone of the repository</p><pre class="cmd"><code>' + e(c) + '</code></pre>' : '');
};

"""Check a DIMACS certificate for R(3,k) whose graph is the complement of a circulant, as registration/REGISTRATION_intake.md
Amendment 2 requires: one exact checker (clique.c) on every color, each whole graph checked with vertex 0 fixed.

usage: python3 intake/check_r3_circulant_whole.py FILE.clq LISTS.json K MAC_OUT_DIR OUTDIR

FILE.clq        the certificate as fetched at its fixed address
LISTS.json      the distance lists of Table 7 (the file the Mac run was built from)
K               the forbidden independent-set size of the triangle-free graph (R(3,K))
MAC_OUT_DIR     the answers of the Mac run, one file R3_K_tN.out per graph, beside the folder graphs/ of its inputs
OUTDIR          where checks.jsonl and the compiled checker go

The graph in the file (G) has no K_K and no independent set of 3 exactly when its complement H, a triangle-free
circulant, has no triangle and no independent set of K. The first is checked here on the whole graph. The second is the
Mac run, of each whole graph with clique.c --sym. This script checks that the graph it ran is this file's complement and
that it answered NONE, and runs the controls.
"""
import os, sys, json, time, random, hashlib, subprocess, glob
import pynauty

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, lists, K, macout, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
os.makedirs(os.path.join(out, 'bin'), exist_ok=True)
log = open(os.path.join(out, 'checks.jsonl'), 'a')


def record(**kw):
    kw['logged_at'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    log.write(json.dumps(kw, sort_keys=True) + '\n')
    log.flush()
    print(json.dumps(kw, sort_keys=True), flush=True)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def text(M):
    return '%d\n' % len(M) + ''.join(''.join('1' if x else '0' for x in row) + '\n' for row in M)


CL = os.path.join(out, 'bin', 'clique')
subprocess.run(['cc', '-O2', '-o', CL, os.path.join(ROOT, 'clique.c')], check=True)
record(step='compile', checker='clique', source='clique.c',
       source_sha256=sha(open(os.path.join(ROOT, 'clique.c'), 'rb').read()))


def ask(M, size, what, complement=False, timeout=3600, sym=False):
    body = text(M)
    args = [CL, str(size)] + (['--sym'] if sym else []) + (['--complement'] if complement else [])
    t = time.time()
    try:
        ans = subprocess.run(args, input=body, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except subprocess.TimeoutExpired:
        ans = 'TIMEOUT after %d s' % timeout
    record(step=what, checker='clique', clique_size=size, complement=complement, sym=sym, input_sha256=sha(body.encode()),
           answer=ans, seconds=round(time.time() - t, 1))
    return ans


# read the DIMACS file with this script's own reader
raw = open(src, 'rb').read()
t = None
E = []
for line in raw.decode().splitlines():
    f = line.split()
    if not f or f[0] == 'c':
        continue
    if f[0] == 'p':
        t, m = int(f[2]), int(f[3])
    elif f[0] == 'e':
        a, b = int(f[1]) - 1, int(f[2]) - 1
        if a == b or not (0 <= a < t and 0 <= b < t):
            raise SystemExit('bad edge line: %r' % line)
        E.append((a, b))
G = [[False] * t for _ in range(t)]
for a, b in E:
    G[a][b] = G[b][a] = True
edges = sum(map(sum, G)) // 2
record(step='read', file=os.path.basename(src), file_sha256=sha(raw), n=t, edge_lines=len(E), edges=edges,
       header_edges=m, reader='own DIMACS reader (vertices 1..n read as 0..n-1)')
if edges != len(E) or edges != m:
    raise SystemExit('repeated edges or a header that does not match')

H = [[i != j and not G[i][j] for j in range(t)] for i in range(t)]

# the rotation i -> i+1 is an automorphism (tested on every pair, never assumed)
rot = all(G[i][j] == G[(i + 1) % t][(j + 1) % t] for i in range(t) for j in range(t))
record(step='automorphism i -> i+1 mod n', holds=rot)
if not rot:
    raise SystemExit('not circulant')

# the complement is the Table 7 circulant the Mac run was built from
tt, D = json.load(open(lists))[str(K)]
S = {d % tt for d in D} | {(-d) % tt for d in D}
same = tt == t and all(H[i][j] == ((j - i) % t in S) for i in range(t) for j in range(t) if i != j)
record(step='complement equals the Table 7 circulant', lists_sha256=sha(open(lists, 'rb').read()), K=K, same=same)
if not same:
    raise SystemExit('the file is not the complement of the Table 7 circulant')

cert = pynauty.certificate(pynauty.Graph(t, adjacency_dict={i: [j for j in range(t) if G[i][j]] for i in range(t)}))
record(step='canonical form', tool='pynauty %s certificate' % pynauty.__version__, canonical_hash=sha(cert))

ok = True
# color 1 of the witness: the non-edges of G, the edges of H. No triangle, on the whole graph
ok &= ask(H, 3, 'witness: no triangle in the complement, whole graph').startswith('NONE')
ok &= ask(H, 2, 'control: smaller clique').startswith('FOUND')
P = [row[:] for row in H]
for x in (0, 1, 2):
    for y in (0, 1, 2):
        if x != y:
            P[x][y] = True
ok &= ask(P, 3, 'control: planted triangle').startswith('FOUND')

# color 2: the edges of G, independent sets of K in H. The Mac checked each whole graph with clique.c --sym
# (vertex 0 fixed, exact for a vertex-transitive graph). Its input is the graph written by make_graphs.py from the
# distance list, which must be byte for byte the complement H built here from the file
whole = text(H)
macin = os.path.join(macout, '..', 'graphs', 'R3_%d_t%d.txt' % (K, t))
same_in = os.path.exists(macin) and open(macin).read() == whole
record(step='graph run on the Mac', input_sha256=sha(whole.encode()), same_as_mac_input=same_in)
ok &= same_in
p = os.path.join(macout, 'R3_%d_t%d.out' % (K, t))
a = open(p).read().split() if os.path.exists(p) else []
record(step='witness: no independent set of K in the complement (Mac run, --sym)', answer=' '.join(a[:2]),
       seconds=int(a[-1]) if a and a[-1].isdigit() else None)
ok &= a[:2] == ['NONE', str(K - 1)]

# the pieces through vertex 0, made here, are used only for the controls below
A = [u for u in range(1, t) if not H[0][u]]
pieces = {}
for i, v in enumerate(A):
    B = [u for u in A[i + 1:] if not H[v][u]]
    if len(B) >= K - 2:
        pieces['R3_%d_v%03d' % (K, v)] = [[H[a][b] for b in B] for a in B]

# control on the whole-graph path the Mac used: an independent set of K planted through vertex 0 is found by --sym
P = [row[:] for row in H]
vs = [0] + random.Random(3).sample(range(1, t), K - 1)
for x in vs:
    for y in vs:
        P[x][y] = False
ok &= ask(P, K, 'control: planted independent set through vertex 0, whole graph, --sym', complement=True,
          sym=True, timeout=3600).startswith('FOUND')

# controls on the pieces: a planted independent set of K-2 is found, and one of K-3 is found in a piece where one is known to exist
small = sorted(pieces, key=lambda k: len(pieces[k]))
k = small[len(small) // 2]
M = [row[:] for row in pieces[k]]
vs = random.Random(1).sample(range(len(M)), K - 2)
for x in vs:
    for y in vs:
        M[x][y] = False
ok &= ask(M, K - 2, 'control: planted independent set in piece %s' % k, complement=True).startswith('FOUND')
# an independent set of K-1 in H, found by intake/local_search_is.c and checked here, is moved onto vertex 0 by a
# rotation, and clique.c must then find K-3 vertices in the piece of its second smallest vertex
LS = os.path.join(out, 'bin', 'local_search_is')
subprocess.run(['cc', '-O2', '-o', LS, os.path.join(ROOT, 'intake', 'local_search_is.c')], check=True)
dist = sorted({min(d, t - d) for d in S})
p = subprocess.run([LS, str(t), str(K - 1), '1'], input=' '.join(map(str, dist)), capture_output=True, text=True,
                   timeout=1800).stdout.split()
best = sorted(int(x) for x in p[1:]) if p and p[0] != 'best' else []
indep = all(not H[a][b] for a in best for b in best)
record(step='local search for an independent set of K-1 in the complement',
       source_sha256=sha(open(os.path.join(ROOT, 'intake', 'local_search_is.c'), 'rb').read()),
       size=len(best), independent_checked_here=indep, vertices=best)
best = best[:K - 1] if indep else []
found = False
if len(best) == K - 1:
    sh = sorted((u - best[0]) % t for u in best)
    k = 'R3_%d_v%03d' % (K, sh[1])
    found = k in pieces and ask(pieces[k], K - 3, 'control: smaller independent set in piece %s' % k,
                                complement=True, timeout=1800).startswith('FOUND')
ok &= found
record(step='result', all_passed=bool(ok))
print('ALL PASSED' if ok else 'NOT PASSED', flush=True)

"""Check a multicolor witness in colormat form as registration/REGISTRATION_intake.md requires.

usage: python3 intake/check_colormat.py FILE K0,K1,... OUTDIR [--circulant]

FILE: n lines of n digits (gzip allowed), digit = color of edge ij, colors numbered from 0 in the order of the
bounds K0, K1, ...; the diagonal is ignored. Color c must contain no clique of size Kc.

--circulant: the symmetry reduction of phase-2 Amendment 1, for a coloring invariant under i -> i + 1 mod n. Both
readers' matrices are first checked to satisfy color(i, j) = color(0, j - i mod n) for every pair, so the rotation is an
automorphism of every color and the group it generates is transitive. Every clique then has a copy through vertex 0, so
clique.c runs with --sym on the whole color graph and gen0 runs on the color-c neighborhood of vertex 0 with size Kc - 1.
Controls are run on the same reduced problems.
"""
import os, sys, gzip, json, time, random, hashlib, subprocess
import numpy as np
import pynauty

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, ks, out = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
CIRC = '--circulant' in sys.argv[4:]
os.makedirs(out, exist_ok=True)
log = open(os.path.join(out, 'checks.jsonl'), 'a')


def record(**kw):
    kw['logged_at'] = time.strftime('%Y-%m-%dT%H:%M:%S%z')
    log.write(json.dumps(kw, sort_keys=True) + '\n')
    log.flush()
    print(json.dumps(kw, sort_keys=True), flush=True)


def raw(path):
    b = open(path, 'rb').read()
    return gzip.decompress(b) if path.endswith('.gz') else b


def read_numpy(data):
    """Reader for clique.c: numpy over the bytes of each line."""
    lines = [l for l in data.split(b'\n') if l.strip()]
    a = np.array([np.frombuffer(l.strip(), dtype=np.uint8) - 48 for l in lines], dtype=np.int64)
    return [[-1 if i == j else int(a[i][j]) for j in range(len(a))] for i in range(len(a))]


def read_own(data):
    """Reader for gen0: plain Python, character by character."""
    rows, row = [], []
    for ch in data.decode('ascii'):
        if ch == '\n':
            if row:
                rows.append(row)
            row = []
        elif ch in '0123456789':
            row.append(int(ch))
        elif ch not in ' \r\t':
            raise SystemExit('unexpected character %r' % ch)
    if row:
        rows.append(row)
    n = len(rows)
    return [[-1 if i == j else rows[i][j] for j in range(n)] for i in range(n)]


def text(a, color):
    n = len(a)
    return '%d\n' % n + ''.join(''.join('1' if i != j and a[i][j] == color else '0' for j in range(n)) + '\n'
                                for i in range(n))


def nbhd(a, color):
    """The color-c neighborhood of vertex 0, as a coloring of its own (only color c matters to gen0)."""
    vs = [v for v in range(1, len(a)) if a[0][v] == color]
    return [[a[x][y] for y in vs] for x in vs]


def ask(checker, a, color, size, what):
    t = time.time()
    args = [os.path.join(out, 'bin', checker)]
    if CIRC and checker == 'clique':
        args += [str(size), '--sym']
    elif CIRC and checker == 'gen0':
        a, size = nbhd(a, color), size - 1
        args += [str(size)]
    else:
        args += [str(size)]
    body = text(a, color)
    try:
        p = subprocess.run(args, input=body, capture_output=True, text=True,
                           timeout=3600)
        ans = p.stdout.strip()
    except subprocess.TimeoutExpired:
        ans = 'TIMEOUT after 3600 s'
    record(step=what, checker=' '.join([checker] + args[2:]) + (' (vertex-0 neighborhood, size - 1)' if CIRC and checker == 'gen0' else ''),
           color=color, clique_size=size, n_input=len(a),
           input_sha256=hashlib.sha256(body.encode()).hexdigest(), answer=ans, seconds=round(time.time() - t, 1))
    return ans


def plant(a, color, size, seed):
    b = [row[:] for row in a]
    vs = random.Random(seed).sample(range(len(a)), size)
    if CIRC:  # the reduced checks see only cliques through vertex 0, so the planted clique contains it
        vs = [0] + random.Random(seed).sample(range(1, len(a)), size - 1)
    for x in vs:
        for y in vs:
            if x != y:
                b[x][y] = color
    return b


def canonical_hash(a, r):
    """pynauty certificate of the layered graph: vertex (v, l) for each bit l of c + 1, (v, l) joined to (v, l')
    for every l != l', (u, l) joined to (v, l) when bit l of (color of uv) + 1 is set; the layers are the parts of
    the vertex coloring. Two colorings get the same hash exactly when one is the other with the vertices renamed
    and the colors kept as numbered."""
    n, L = len(a), (r).bit_length()
    adj = {x: [] for x in range(n * L)}
    for v in range(n):
        for l in range(L):
            for l2 in range(l + 1, L):
                adj[l * n + v].append(l2 * n + v)
    for u in range(n):
        for v in range(u + 1, n):
            c = a[u][v] + 1
            for l in range(L):
                if c >> l & 1:
                    adj[l * n + u].append(l * n + v)
    g = pynauty.Graph(n * L, adjacency_dict=adj, vertex_coloring=[set(range(l * n, (l + 1) * n)) for l in range(L)])
    return hashlib.sha256(pynauty.certificate(g)).hexdigest()


os.makedirs(os.path.join(out, 'bin'), exist_ok=True)
for name, path in (('clique', os.path.join(ROOT, 'clique.c')),
                   ('gen0', os.path.join(ROOT, 'phase2/scripts_as_run/build_round2/checker/gen0.c'))):
    subprocess.run(['cc', '-O2', '-o', os.path.join(out, 'bin', name), path], check=True)
    record(step='compile', checker=name, source=os.path.relpath(path, ROOT),
           source_sha256=hashlib.sha256(open(path, 'rb').read()).hexdigest())

data = raw(src)
A, B = read_numpy(data), read_own(data)
n = len(A)
r = len(ks)
square = all(len(row) == n for row in B) and len(B) == n
symmetric = all(B[i][j] == B[j][i] for i in range(n) for j in range(n))
colors = sorted({B[i][j] for i in range(n) for j in range(n) if i != j})
record(step='read', file=os.path.basename(src), file_sha256=hashlib.sha256(open(src, 'rb').read()).hexdigest(),
       content_sha256=hashlib.sha256(data).hexdigest(), n=n, colors=colors, square=square, symmetric=symmetric,
       readers_agree=A == B, reader_for_clique='numpy over each line', reader_for_gen0='own character reader')
if A != B or not square or not symmetric or colors != list(range(r)):
    raise SystemExit('the readers disagree, or the matrix is not a symmetric coloring with colors 0..%d' % (r - 1))
if CIRC:
    rot = [all(M[i][j] == M[0][(j - i) % n] for i in range(n) for j in range(n) if i != j) for M in (A, B)]
    record(step='reduction', kind='circulant (phase-2 Amendment 1)', automorphism='i -> i + 1 mod n',
           checked_on_both_readers=rot, transitive=True)
    if not all(rot):
        raise SystemExit('--circulant given, but the coloring is not invariant under i -> i + 1 mod n')
record(step='canonical form', tool='pynauty %s certificate of the layered graph (see canonical_hash)' % pynauty.__version__,
       canonical_hash=canonical_hash(B, r))

ok = True
for checker, M in (('clique', A), ('gen0', B)):
    for c, k in enumerate(ks):
        ok &= ask(checker, M, c, k, 'witness').startswith('NONE')
        ok &= ask(checker, M, c, k - 1, 'control: smaller clique').startswith('FOUND')
        ok &= ask(checker, plant(M, c, k, c + 1), c, k, 'control: planted clique').startswith('FOUND')

tmp = os.path.join(out, 'bin', 'input.colormat')
open(tmp, 'wb').write(data)
t = time.time()
p = subprocess.run([sys.executable, os.path.join(ROOT, 'verify_ramsey.py'), 'colormat', tmp, ','.join(map(str, ks))],
                   capture_output=True, text=True)
os.remove(tmp)
record(step='verify_ramsey', answer=p.stdout.strip().split('\n')[-1] if p.stdout.strip() else p.stderr.strip(),
       seconds=round(time.time() - t, 1))
ok &= 'PASS' in p.stdout
record(step='result', all_passed=bool(ok))
print('ALL PASSED' if ok else 'NOT PASSED', flush=True)

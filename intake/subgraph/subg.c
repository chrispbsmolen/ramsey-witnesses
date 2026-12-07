/*
 * subg.c: exact search for a copy of a pattern graph H inside a host graph G
 * (a subgraph, not necessarily induced: an injective map of the vertices of H
 * into G that sends every edge of H to an edge of G).
 *
 * This is checker (a) of the phase 3 registration: a backtracking search written
 * here, with its own file readers. Checker (b) is subg_vf2.py (networkx VF2).
 *
 * Usage:
 *   subg find  PATTERNS HOSTS      for each host and each pattern: "found" + a map, or "none"
 *   subg count PATTERNS HOSTS      for each host and each pattern: the number of injective maps
 *   subg colormat-find PATTERNS COLORMAT COLOR
 *        host = the graph of color COLOR in a color matrix file (n lines of n digits,
 *        diagonal ignored), as used elsewhere in this repository.
 *
 * PATTERNS: one pattern per line: name k m u1 v1 u2 v2 ... (vertices 0..k-1).
 * HOSTS:    graph6, one graph per line (as written by nauty's geng).
 *
 * Output lines: host_index pattern_name result
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXK 64

typedef uint64_t word;

typedef struct {
    char name[64];
    int k, m;
    int eu[MAXK * MAXK], ev[MAXK * MAXK];
} Pattern;

typedef struct {
    int n, words;
    word *adj;      /* n rows of `words` words */
    int *deg;
} Host;

static void die(const char *msg) __attribute__((noreturn));
static void die(const char *msg) { fprintf(stderr, "subg: %s\n", msg); exit(2); }

static int read_patterns(const char *path, Pattern **out) {
    FILE *f = fopen(path, "r");
    if (!f) die("cannot open patterns file");
    int cap = 16, cnt = 0;
    Pattern *p = malloc(sizeof(Pattern) * cap);
    char name[64];
    while (fscanf(f, "%63s", name) == 1) {
        if (cnt == cap) { cap *= 2; p = realloc(p, sizeof(Pattern) * cap); }
        Pattern *q = &p[cnt];
        strcpy(q->name, name);
        if (fscanf(f, "%d %d", &q->k, &q->m) != 2) die("bad pattern header");
        if (q->k < 1 || q->k > MAXK) die("pattern size out of range");
        for (int i = 0; i < q->m; i++) {
            if (fscanf(f, "%d %d", &q->eu[i], &q->ev[i]) != 2) die("bad pattern edge");
            if (q->eu[i] < 0 || q->eu[i] >= q->k || q->ev[i] < 0 || q->ev[i] >= q->k || q->eu[i] == q->ev[i])
                die("pattern edge out of range");
        }
        cnt++;
    }
    fclose(f);
    *out = p;
    return cnt;
}

static void host_alloc(Host *h, int n) {
    h->n = n;
    h->words = (n + 63) / 64;
    if (h->words == 0) h->words = 1;
    h->adj = calloc((size_t)n * h->words + 1, sizeof(word));
    h->deg = calloc(n + 1, sizeof(int));
}

static void host_free(Host *h) { free(h->adj); free(h->deg); }

static inline void setedge(Host *h, int a, int b) {
    h->adj[(size_t)a * h->words + b / 64] |= (word)1 << (b % 64);
    h->adj[(size_t)b * h->words + a / 64] |= (word)1 << (a % 64);
}
static inline int hasedge(const Host *h, int a, int b) {
    return (h->adj[(size_t)a * h->words + b / 64] >> (b % 64)) & 1;
}

static void host_degrees(Host *h) {
    for (int v = 0; v < h->n; v++) {
        int d = 0;
        for (int w = 0; w < h->words; w++) d += __builtin_popcountll(h->adj[(size_t)v * h->words + w]);
        h->deg[v] = d;
    }
}

/* graph6 decoder written here (format: nauty's formats.txt). */
static int parse_graph6(const char *s, Host *h) {
    const unsigned char *p = (const unsigned char *)s;
    int n;
    if (*p == '>') die("graph6 header not supported");
    if (p[0] < 63 || p[0] > 126) return -1;
    if (p[0] != 126) { n = p[0] - 63; p += 1; }
    else if (p[1] != 126) { n = ((p[1] - 63) << 12) | ((p[2] - 63) << 6) | (p[3] - 63); p += 4; }
    else die("graph6 sizes above 258047 not supported");
    host_alloc(h, n);
    int bit = 0, val = 0, have = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            if (have == 0) {
                if (*p < 63 || *p > 126) die("bad graph6 character");
                val = *p++ - 63; have = 6;
            }
            have--;
            bit = (val >> have) & 1;
            if (bit) setedge(h, i, j);
        }
    host_degrees(h);
    return n;
}

/* ---- search ---- */

typedef struct {
    const Host *h;
    const Pattern *pt;
    int order[MAXK];             /* pattern vertices in search order */
    int pdeg[MAXK];
    int nprev[MAXK];             /* number of earlier neighbours of order[i] */
    int prev[MAXK][MAXK];        /* positions (in order) of those neighbours */
    int img[MAXK];               /* image of order[i] */
    word *used;
    word *cand;                  /* MAXK rows of h->words */
    long long count;
    int find_only, found;
} Search;

static void plan(Search *s) {
    const Pattern *pt = s->pt;
    int k = pt->k;
    static int padj[MAXK][MAXK];
    memset(padj, 0, sizeof(padj));
    memset(s->pdeg, 0, sizeof(s->pdeg));
    for (int e = 0; e < pt->m; e++) {
        int a = pt->eu[e], b = pt->ev[e];
        if (!padj[a][b]) { padj[a][b] = padj[b][a] = 1; s->pdeg[a]++; s->pdeg[b]++; }
    }
    int placed[MAXK] = {0}, pos[MAXK];
    for (int i = 0; i < k; i++) {
        /* most already-placed neighbours, then highest degree, then lowest label */
        int best = -1, bc = -1, bd = -1;
        for (int v = 0; v < k; v++) {
            if (placed[v]) continue;
            int c = 0;
            for (int u = 0; u < k; u++) if (placed[u] && padj[u][v]) c++;
            if (c > bc || (c == bc && s->pdeg[v] > bd)) { best = v; bc = c; bd = s->pdeg[v]; }
        }
        s->order[i] = best; placed[best] = 1; pos[best] = i;
        s->nprev[i] = 0;
        for (int j = 0; j < i; j++)
            if (padj[s->order[j]][best]) s->prev[i][s->nprev[i]++] = j;
    }
    (void)pos;
}

static void extend(Search *s, int i) {
    const Host *h = s->h;
    int k = s->pt->k, W = h->words;
    if (i == k) { s->count++; if (s->find_only) s->found = 1; return; }
    word *c = s->cand + (size_t)i * W;
    if (s->nprev[i] == 0) {
        for (int w = 0; w < W; w++) c[w] = ~(word)0;
        if (h->n % 64) c[W - 1] &= (((word)1 << (h->n % 64)) - 1);
    } else {
        const word *a = h->adj + (size_t)s->img[s->prev[i][0]] * W;
        for (int w = 0; w < W; w++) c[w] = a[w];
        for (int t = 1; t < s->nprev[i]; t++) {
            const word *b = h->adj + (size_t)s->img[s->prev[i][t]] * W;
            for (int w = 0; w < W; w++) c[w] &= b[w];
        }
    }
    for (int w = 0; w < W; w++) c[w] &= ~s->used[w];
    int need = s->pdeg[s->order[i]];
    for (int w = 0; w < W; w++) {
        word x = c[w];
        while (x) {
            int b = __builtin_ctzll(x);
            x &= x - 1;
            int v = w * 64 + b;
            if (h->deg[v] < need) continue;
            s->img[i] = v;
            s->used[w] |= (word)1 << b;
            extend(s, i + 1);
            s->used[w] &= ~((word)1 << b);
            if (s->found) return;
        }
    }
}

static long long run(const Host *h, const Pattern *pt, int find_only, int *map_out) {
    Search s;
    memset(&s, 0, sizeof(s));
    s.h = h; s.pt = pt; s.find_only = find_only;
    if (pt->k > h->n) return 0;
    plan(&s);
    s.used = calloc(h->words, sizeof(word));
    s.cand = calloc((size_t)MAXK * h->words, sizeof(word));
    extend(&s, 0);
    if (s.found && map_out)
        for (int i = 0; i < pt->k; i++) map_out[s.order[i]] = s.img[i];
    free(s.used); free(s.cand);
    return s.count;
}

/* independent re-check of a reported map against the raw edge lists */
static int map_ok(const Host *h, const Pattern *pt, const int *map) {
    for (int i = 0; i < pt->k; i++)
        for (int j = i + 1; j < pt->k; j++) if (map[i] == map[j]) return 0;
    for (int e = 0; e < pt->m; e++) if (!hasedge(h, map[pt->eu[e]], map[pt->ev[e]])) return 0;
    return 1;
}

static void report(long idx, const Host *h, const Pattern *pt, int find_only) {
    int map[MAXK];
    long long c = run(h, pt, find_only, map);
    if (!find_only) { printf("%ld %s %lld\n", idx, pt->name, c); return; }
    if (c == 0) { printf("%ld %s none\n", idx, pt->name); return; }
    if (!map_ok(h, pt, map)) die("internal error: reported map is not a copy");
    printf("%ld %s found", idx, pt->name);
    for (int i = 0; i < pt->k; i++) printf(" %d", map[i]);
    printf("\n");
}

static int read_colormat(const char *path, int color, Host *h) {
    FILE *f = fopen(path, "r");
    if (!f) die("cannot open color matrix");
    /* first pass: count rows */
    char *line = NULL; size_t cap = 0; ssize_t len; int n = 0;
    while ((len = getline(&line, &cap, f)) > 0) {
        int nonblank = 0;
        for (ssize_t i = 0; i < len; i++) if (line[i] > ' ') nonblank = 1;
        if (nonblank) n++;
    }
    rewind(f);
    host_alloc(h, n);
    int r = 0;
    while ((len = getline(&line, &cap, f)) > 0) {
        int c = 0;
        int nonblank = 0;
        for (ssize_t i = 0; i < len; i++) if (line[i] > ' ') nonblank = 1;
        if (!nonblank) continue;
        for (ssize_t i = 0; i < len; i++) {
            if (line[i] <= ' ') continue;
            if (line[i] < '0' || line[i] > '9') die("color matrix: bad character");
            if (c >= n) die("color matrix: row too long");
            if (c != r && line[i] - '0' == color) {
                if (c > r) setedge(h, r, c);
            }
            c++;
        }
        if (c != n) die("color matrix: row length differs from number of rows");
        r++;
    }
    free(line);
    fclose(f);
    /* symmetry: the matrix must agree with its transpose in this color */
    /* (re-read and compare) */
    f = fopen(path, "r");
    char **rows = malloc(sizeof(char *) * n);
    r = 0; line = NULL; cap = 0;
    while ((len = getline(&line, &cap, f)) > 0) {
        int nonblank = 0;
        for (ssize_t i = 0; i < len; i++) if (line[i] > ' ') nonblank = 1;
        if (!nonblank) continue;
        rows[r] = malloc(n + 1);
        int c = 0;
        for (ssize_t i = 0; i < len; i++) if (line[i] > ' ') rows[r][c++] = line[i];
        r++;
    }
    for (int a = 0; a < n; a++)
        for (int b = a + 1; b < n; b++)
            if (rows[a][b] != rows[b][a]) die("color matrix is not symmetric");
    for (int a = 0; a < n; a++) free(rows[a]);
    free(rows); free(line); fclose(f);
    host_degrees(h);
    return n;
}

int main(int argc, char **argv) {
    if (argc < 4) die("usage: subg find|count PATTERNS HOSTS  |  subg colormat-find PATTERNS COLORMAT COLOR");
    Pattern *pats; int np = read_patterns(argv[2], &pats);
    if (strcmp(argv[1], "colormat-find") == 0) {
        if (argc != 5) die("colormat-find needs PATTERNS COLORMAT COLOR");
        Host h; read_colormat(argv[3], atoi(argv[4]), &h);
        for (int p = 0; p < np; p++) report(0, &h, &pats[p], 1);
        host_free(&h);
        return 0;
    }
    int find_only;
    if (strcmp(argv[1], "find") == 0) find_only = 1;
    else if (strcmp(argv[1], "count") == 0) find_only = 0;
    else die("unknown mode");
    FILE *f = fopen(argv[3], "r");
    if (!f) die("cannot open hosts file");
    char *line = NULL; size_t cap = 0; ssize_t len; long idx = 0;
    while ((len = getline(&line, &cap, f)) > 0) {
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = 0;
        if (len == 0) continue;
        Host h;
        if (parse_graph6(line, &h) < 0) die("bad graph6 line");
        for (int p = 0; p < np; p++) report(idx, &h, &pats[p], find_only);
        host_free(&h);
        idx++;
    }
    free(line); fclose(f); free(pats);
    return 0;
}

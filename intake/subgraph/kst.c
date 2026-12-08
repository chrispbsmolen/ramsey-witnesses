/* kst.c: does color C of a coloring contain K_{s,t}?  A graph contains K_{s,t} (s <= t) exactly when some s
   vertices have at least t common neighbors outside themselves (common neighbors are never among the s).
   usage: kst FILE COLOR S T      FILE: n lines of n digits (the color of edge ij; diagonal ignored)
   prints "FOUND v1 .. vs" (the s vertices) or "NONE"; exit 0. Own reader; bitsets of up to 64 vertices. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint64_t u64;
static int n, S, T, pick[8];
static u64 nb[64];
static int rec(int start, int depth, u64 common) {
    if (depth == S) return __builtin_popcountll(common) >= T;
    for (int v = start; v < n; v++) {
        u64 c = common & nb[v];
        if (__builtin_popcountll(c) < T) continue;      /* adding vertices only shrinks the common set */
        pick[depth] = v;
        if (rec(v + 1, depth + 1, c)) return 1;
    }
    return 0;
}
int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: kst FILE COLOR S T\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror(argv[1]); return 2; }
    char color = argv[2][0]; S = atoi(argv[3]); T = atoi(argv[4]);
    if (S < 1 || S > 8 || T < S) { fprintf(stderr, "need 1 <= S <= 8, S <= T\n"); return 2; }
    static char line[4096]; char rows[64][66]; n = 0;
    while (fgets(line, sizeof line, f)) {
        int len = 0; char buf[66];
        for (char *p = line; *p; p++) if (*p >= '0' && *p <= '9') { if (len >= 65) { fprintf(stderr, "row too long\n"); return 2; } buf[len++] = *p; }
        if (len == 0) continue;
        if (n >= 64) { fprintf(stderr, "more than 64 rows\n"); return 2; }
        buf[len] = 0; strcpy(rows[n++], buf);
    }
    for (int i = 0; i < n; i++) {
        if ((int)strlen(rows[i]) != n) { fprintf(stderr, "row %d has length %d, expected %d\n", i, (int)strlen(rows[i]), n); return 2; }
        nb[i] = 0;
        for (int j = 0; j < n; j++) if (j != i && rows[i][j] == color) nb[i] |= 1ULL << j;
    }
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (i != j && ((nb[i] >> j) & 1) != ((nb[j] >> i) & 1)) { fprintf(stderr, "not symmetric\n"); return 2; }
    u64 all = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
    /* the s vertices are removed from the common set by their own neighborhoods (no loops) */
    if (rec(0, 0, all)) { printf("FOUND"); for (int i = 0; i < S; i++) printf(" %d", pick[i]); printf("\n"); }
    else printf("NONE\n");
    return 0;
}

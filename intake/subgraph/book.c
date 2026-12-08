/* book.c: does color C of a coloring contain the book B_n = K2 + nK1 (n >= 2)?  A graph contains B_n exactly when
   one of its edges has at least n common neighbors (registration, Amendment 4).
   usage: book FILE COLOR N      FILE: lines of n digits (the color of edge ij; diagonal ignored)
   prints "FOUND u v" (an edge of the color with N common neighbors) or "NONE"; exit 0. Own reader. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 512
#define W ((MAXN + 63) / 64)
typedef uint64_t u64;
static u64 nb[MAXN][W];
static char rows[MAXN][MAXN + 2];
int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: book FILE COLOR N\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror(argv[1]); return 2; }
    char color = argv[2][0];
    int need = atoi(argv[3]);
    if (need < 1) { fprintf(stderr, "need N >= 1\n"); return 2; }
    static char line[MAXN * 2 + 16];
    int n = 0;
    while (fgets(line, sizeof line, f)) {
        int len = 0;
        for (char *p = line; *p; p++)
            if (*p >= '0' && *p <= '9') {
                if (len >= MAXN) { fprintf(stderr, "row too long\n"); return 2; }
                rows[n][len++] = *p;
            }
        if (len == 0) continue;
        rows[n][len] = 0;
        if (++n > MAXN) { fprintf(stderr, "too many rows\n"); return 2; }
    }
    for (int i = 0; i < n; i++)
        if ((int)strlen(rows[i]) != n) { fprintf(stderr, "row %d has length %d, expected %d\n", i, (int)strlen(rows[i]), n); return 2; }
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j && (rows[i][j] == color) != (rows[j][i] == color)) { fprintf(stderr, "not symmetric\n"); return 2; }
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j && rows[i][j] == color) nb[i][j / 64] |= 1ULL << (j % 64);
    for (int u = 0; u < n; u++)
        for (int v = u + 1; v < n; v++) {
            if (rows[u][v] != color) continue;
            int c = 0;
            for (int w = 0; w < W; w++) c += __builtin_popcountll(nb[u][w] & nb[v][w]);
            if (c >= need) { printf("FOUND %d %d\n", u, v); return 0; }
        }
    printf("NONE\n");
    return 0;
}

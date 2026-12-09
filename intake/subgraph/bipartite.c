/* Bipartiteness of one color of a color matrix (the phase-3 registration, Amendment 5).
   An odd cycle cannot occur in a bipartite graph, so for an odd cycle C_m a color that is bipartite has no copy.
   usage: bipartite COLORMAT COLOR    prints BIPARTITE or NOT_BIPARTITE
   Reads the color matrix itself (n lines of n digits, whitespace ignored, the diagonal ignored).
   Breadth-first 2-coloring of every component. */
#include <stdio.h>
#include <stdlib.h>
#include <ctype.h>

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: bipartite COLORMAT COLOR\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror(argv[1]); return 2; }
    int color = atoi(argv[2]);
    int cap = 1 << 16, len = 0, ch;
    char *buf = malloc(cap);
    int n = 0, col = 0, rowlen = -1;
    while ((ch = fgetc(f)) != EOF) {
        if (ch == '\n') {
            if (col > 0) {
                if (rowlen < 0) rowlen = col;
                else if (col != rowlen) { fprintf(stderr, "bipartite: ragged row\n"); return 2; }
                n++;
            }
            col = 0;
            continue;
        }
        if (isspace(ch)) continue;
        if (!isdigit(ch)) { fprintf(stderr, "bipartite: bad character\n"); return 2; }
        if (len == cap) { cap *= 2; buf = realloc(buf, cap); }
        buf[len++] = (char)ch;
        col++;
    }
    if (col > 0) { if (rowlen < 0) rowlen = col; else if (col != rowlen) { fprintf(stderr, "bipartite: ragged row\n"); return 2; } n++; }
    fclose(f);
    if (n != rowlen || len != n * n) { fprintf(stderr, "bipartite: not square\n"); return 2; }
    int *side = malloc(sizeof(int) * n), *queue = malloc(sizeof(int) * n);
    for (int i = 0; i < n; i++) side[i] = -1;
    for (int s = 0; s < n; s++) {
        if (side[s] >= 0) continue;
        int head = 0, tail = 0;
        side[s] = 0; queue[tail++] = s;
        while (head < tail) {
            int u = queue[head++];
            for (int w = 0; w < n; w++) {
                if (w == u || buf[u * n + w] - '0' != color) continue;
                if (side[w] < 0) { side[w] = 1 - side[u]; queue[tail++] = w; }
                else if (side[w] == side[u]) { printf("NOT_BIPARTITE\n"); return 0; }
            }
        }
    }
    printf("BIPARTITE\n");
    return 0;
}

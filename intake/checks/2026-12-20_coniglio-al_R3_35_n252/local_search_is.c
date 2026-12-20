/* local_search_is: looks for an independent set of at least s vertices in a circulant graph by a randomized local
   search (insert a free vertex, or insert a vertex and drop its neighbours in the set). It proves nothing: whatever it
   prints is checked again by the caller. Used only to set up a control for clique.c.
   Usage: local_search_is n s seed < distances    (i ~ j iff (j - i) mod n or (i - j) mod n is a distance)
   Output: "<size> <vertices...>" or "best <size>". */
#include <stdio.h>
#include <stdlib.h>
static int n, *S;
static int adj(int a, int b) { return S[((b - a) % n + n) % n]; }
int main(int argc, char **argv) {
    if (argc != 4) return 2;
    n = atoi(argv[1]); int s = atoi(argv[2]); srand(atoi(argv[3]));
    S = calloc(n, sizeof(int)); int d;
    while (scanf("%d", &d) == 1) { S[((d % n) + n) % n] = 1; S[((-d % n) + n) % n] = 1; }
    int *in = calloc(n, sizeof(int)), *tight = calloc(n, sizeof(int)), best = 0, sz = 0;
    for (long it = 0; it < 200000000L; it++) {
        int u = rand() % n;
        if (in[u]) continue;
        if (tight[u] == 0) {
            in[u] = 1; sz++; for (int w = 0; w < n; w++) if (adj(u, w)) tight[w]++;
        } else if (tight[u] == 1 || rand() % 1000 < 3) {
            for (int w = 0; w < n; w++) if (in[w] && adj(u, w)) {
                in[w] = 0; sz--; for (int x = 0; x < n; x++) if (adj(w, x)) tight[x]--;
            }
            in[u] = 1; sz++; for (int w = 0; w < n; w++) if (adj(u, w)) tight[w]++;
        }
        if (sz > best) {
            best = sz;
            if (best >= s) {
                printf("%d", best); for (int w = 0; w < n; w++) if (in[w]) printf(" %d", w); printf("\n");
                return 0;
            }
        }
    }
    printf("best %d\n", best);
    return 1;
}

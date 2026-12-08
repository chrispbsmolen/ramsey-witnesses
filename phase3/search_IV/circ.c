/* exhaustive circulant search: color 0 = Cay(Z_N, +-D), avoid K_{s0,t0} in color 0 and K_{s1,t1} in color 1.
   usage: circ N s0 t0 s1 t1 [stop]   (prints FOUND lines with D; with a 6th argument, stops at the first) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64;
int N;
static int has_kst(u64 *nb, int s, int t){
  /* circulant: some s-set containing 0 */
  if(s==1) return __builtin_popcountll(nb[0])>=t;
  for(int j=1;j<N;j++){ u64 c=nb[0]&nb[j];
    if(s==2){ if(__builtin_popcountll(c)>=t) return 1; continue;}
    for(int k=j+1;k<N;k++) if(__builtin_popcountll(c&nb[k])>=t) return 1; }
  return 0;
}
int main(int argc,char**argv){
  N=atoi(argv[1]); int s0=atoi(argv[2]),t0=atoi(argv[3]),s1=atoi(argv[4]),t1=atoi(argv[5]);
  int h=N/2; long cnt=0;
  u64 full=(N==64)?~0ULL:((1ULL<<N)-1);
  for(u64 m=0;m<(1ULL<<h);m++){
    u64 base=0; for(int d=1;d<=h;d++) if(m>>(d-1)&1){ base|=1ULL<<d; base|=1ULL<<((N-d)%N);}
    u64 nb0[64],nb1[64];
    for(int i=0;i<N;i++){ u64 r=((base<<i)|(base>>(N-i)))&full; if(i==0) r=base; nb0[i]=r; nb1[i]=full&~r&~(1ULL<<i);}
    if(has_kst(nb0,s0,t0)) continue;
    if(has_kst(nb1,s1,t1)) continue;
    printf("FOUND N=%d D=",N); for(int d=1;d<=h;d++) if(m>>(d-1)&1) printf("%d,",d); printf("\n"); cnt++;
    if(argc>6) return 0;
  }
  printf("done %ld\n",cnt); return 0;
}

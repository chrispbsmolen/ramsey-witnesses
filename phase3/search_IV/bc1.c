/* exhaustive search over 2-block circulant colorings plus one vertex, N = 2b + 1: vertices (k, i), k in {0,1},
   i in Z_b, and one more vertex x; (0,i)~(0,j) iff j-i in D00 (symmetric), (1,i)~(1,j) iff j-i in D11 (symmetric),
   (0,i)~(1,j) iff j-i in D01; x is joined to all of block 0 when EXTRA has bit 1 and to all of block 1 when EXTRA
   has bit 2. color 0 = this graph avoids K_{s0,t0}; color 1 = complement avoids K_{s1,t1}.
   usage: bc1 N s0 t0 s1 t1 [stop]   (prints FOUND lines with the three sets and EXTRA) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64;
int N,b; u64 FULL;
static int has(u64 *nb,int s,int t){
  int reps[3]={0,b,2*b};
  for(int r=0;r<3;r++){ int x=reps[r];
    if(s==1){ if(__builtin_popcountll(nb[x])>=t) return 1; continue; }
    for(int j=0;j<N;j++){ if(j==x) continue; u64 c=nb[x]&nb[j];
      if(s==2){ if(__builtin_popcountll(c)>=t) return 1; continue; }
      for(int k=j+1;k<N;k++){ if(k==x) continue; if(__builtin_popcountll(c&nb[k])>=t) return 1; } } }
  return 0;
}
int main(int argc,char**argv){
  N=atoi(argv[1]); int s0=atoi(argv[2]),t0=atoi(argv[3]),s1=atoi(argv[4]),t1=atoi(argv[5]); int stop=argc>6;
  b=(N-1)/2; FULL=(N==64)?~0ULL:((1ULL<<N)-1); int h=b/2; long cnt=0;
  for(u64 m00=0;m00<(1ULL<<h);m00++) for(u64 m11=m00;m11<(1ULL<<h);m11++) for(u64 m01=0;m01<(1ULL<<b);m01++) for(int ex=0;ex<4;ex++){
    u64 nb0[64],nb1[64];
    for(int i=0;i<N;i++) nb0[i]=0;
    for(int i=0;i<b;i++) for(int d=1;d<=h;d++){
      if(m00>>(d-1)&1){ int j=(i+d)%b; nb0[i]|=1ULL<<j; nb0[j]|=1ULL<<i; }
      if(m11>>(d-1)&1){ int j=(i+d)%b; nb0[b+i]|=1ULL<<(b+j); nb0[b+j]|=1ULL<<(b+i); } }
    for(int i=0;i<b;i++) for(int d=0;d<b;d++) if(m01>>d&1){ int j=(i+d)%b; nb0[i]|=1ULL<<(b+j); nb0[b+j]|=1ULL<<i; }
    for(int i=0;i<b;i++){ if(ex&1){ nb0[i]|=1ULL<<(2*b); nb0[2*b]|=1ULL<<i; } if(ex&2){ nb0[b+i]|=1ULL<<(2*b); nb0[2*b]|=1ULL<<(b+i);} }
    for(int i=0;i<N;i++) nb1[i]=FULL&~nb0[i]&~(1ULL<<i);
    if(has(nb0,s0,t0)||has(nb1,s1,t1)) continue;
    printf("FOUND N=%d D00=",N); for(int d=1;d<=h;d++) if(m00>>(d-1)&1) printf("%d,",d);
    printf(" D11="); for(int d=1;d<=h;d++) if(m11>>(d-1)&1) printf("%d,",d);
    printf(" D01="); for(int d=0;d<b;d++) if(m01>>d&1) printf("%d,",d); printf(" EXTRA=%d\n",ex); cnt++;
    if(stop) return 0; }
  printf("done %ld\n",cnt); return 0;
}

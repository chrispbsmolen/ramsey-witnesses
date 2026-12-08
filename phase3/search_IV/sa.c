/* simulated annealing for a 2-coloring of K_N: color 0 avoids K_{s0,t0}, color 1 avoids K_{s1,t1}.
   usage: sa N s0 t0 s1 t1 seed maxiters [INITFILE [T0]]  -> prints FOUND and the coloring (digit = color of edge
   ij) on success, FAIL and the remaining cost otherwise. Cost: over the s-sets of each color, the excess of common
   neighbors over t - 1. Moves: recolor one edge; Metropolis acceptance, geometric cooling with reheating. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef uint64_t u64;
int N; u64 A[64], FULL; int S[2],T[2];
static inline u64 nb(int c,int x){ return c? (FULL & ~A[x] & ~(1ULL<<x)) : A[x]; }
static inline int ex(int cnt,int t){ return cnt>=t? cnt-t+1:0; }
/* cost of color c terms over s-sets containing vertex x (and, if y>=0, not double counting sets containing both) */
static long termsAt(int c,int x,int y){
  int s=S[c],t=T[c]; long r=0; u64 nx=nb(c,x);
  if(s==1) return ex(__builtin_popcountll(nx),t);
  for(int j=0;j<N;j++){ if(j==x) continue; if(y>=0 && j==y && x>y) continue; /* count pair {x,y} once */
    u64 c2=nx&nb(c,j);
    if(s==2){ r+=ex(__builtin_popcountll(c2),t); continue; }
    for(int k=j+1;k<N;k++){ if(k==x) continue; if(y>=0 && x>y && (j==y||k==y)) continue;
      r+=ex(__builtin_popcountll(c2&nb(c,k)),t);} }
  return r;
}
static long local(int u,int v){ long r=0; for(int c=0;c<2;c++){ r+=termsAt(c,u,v)+termsAt(c,v,u);} return r; }
static long total(void){ long r=0; for(int c=0;c<2;c++){ /* each set counted once via smallest member trick: sum over x, divide */
  int s=S[c],t=T[c];
  if(s==1){ for(int x=0;x<N;x++) r+=ex(__builtin_popcountll(nb(c,x)),t); continue;}
  for(int x=0;x<N;x++) for(int j=x+1;j<N;j++){ u64 c2=nb(c,x)&nb(c,j);
    if(s==2){ r+=ex(__builtin_popcountll(c2),t); continue;}
    for(int k=j+1;k<N;k++) r+=ex(__builtin_popcountll(c2&nb(c,k)),t);} } return r; }
static u64 rs; static inline u64 rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
int main(int argc,char**argv){
  N=atoi(argv[1]); S[0]=atoi(argv[2]);T[0]=atoi(argv[3]);S[1]=atoi(argv[4]);T[1]=atoi(argv[5]);
  rs=strtoull(argv[6],0,10)*2654435761ULL+1; long maxit=atol(argv[7]);
  FULL=(N==64)?~0ULL:((1ULL<<N)-1);
  double p=0.5;
  if(argc>8){ FILE*f=fopen(argv[8],"r"); char line[128]; for(int i=0;i<N;i++){ if(!fgets(line,128,f)) return 2; for(int j=0;j<N;j++) if(i!=j && line[j]=='0') A[i]|=1ULL<<j; } fclose(f); }
  else for(int i=0;i<N;i++) for(int j=i+1;j<N;j++) if((rnd()%1000)<p*1000){A[i]|=1ULL<<j;A[j]|=1ULL<<i;}
  double temp0 = argc>9 ? atof(argv[9]) : 2.0;
  long cost=total(); double temp=temp0;
  for(long it=0;it<maxit && cost>0;it++){
    int u=rnd()%N,v=rnd()%N; if(u==v) continue;
    long before=local(u,v); A[u]^=1ULL<<v; A[v]^=1ULL<<u; long after=local(u,v);
    long d=after-before;
    if(d<=0 || (double)(rnd()%1000000)/1e6 < exp(-d/temp)) cost+=d; else { A[u]^=1ULL<<v; A[v]^=1ULL<<u; }
    if(it%1000==0){ temp*=0.999; if(temp<0.05) temp=temp0*0.3; }
  }
  if(cost==0 && total()==0){ printf("FOUND\n"); for(int i=0;i<N;i++){ for(int j=0;j<N;j++) putchar(i==j?'0':((A[i]>>j)&1?'0':'1')); putchar('\n'); } return 0; }
  printf("FAIL cost=%ld\n",cost); return 1;
}

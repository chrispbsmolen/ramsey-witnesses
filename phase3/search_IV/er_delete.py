"""er_delete.py: search for k vertices of the polarity graph ER_q whose deletion leaves min degree >= d.

usage: python3 er_delete.py q d k   (prints the vertex count, the number of absolute points, the degrees, and the
first deletion set found in lexicographic order of the point list, or None). Used for Table IVa, C4 against K1,21:
python3 er_delete.py 5 5 5 gives the points (0,0,1), (1,1,0), (2,1,0), (3,1,0), (4,1,0).
"""
import itertools,sys
def gf(q):
    # returns add, mul tables for GF(q), for q prime (2, 3, 5, 7, 11, 13) or q = 4
    if q in (2,3,5,7,11,13):
        return [[(a+b)%q for b in range(q)] for a in range(q)],[[(a*b)%q for b in range(q)] for a in range(q)]
    if q==4:
        # GF(2)[x]/(x^2+x+1), elements as 2-bit ints
        def m(a,b):
            r=0
            for i in range(2):
                if b>>i&1: r^=a<<i
            for i in (3,2):
                if r>>i&1: r^=0b111<<(i-2)
            return r
        return [[a^b for b in range(4)] for a in range(4)],[[m(a,b) for b in range(4)] for a in range(4)]
    raise ValueError
def er(q):
    add,mul=gf(q)
    pts=[]
    for x in range(q):
        for y in range(q): pts.append((x,y,1))
    for x in range(q): pts.append((x,1,0))
    pts.append((1,0,0))
    def dot(a,b):
        s=0
        for i in range(3): s=add[s][mul[a[i]][b[i]]]
        return s
    n=len(pts); A=[set() for _ in range(n)]; absol=[]
    for i in range(n):
        if dot(pts[i],pts[i])==0: absol.append(i)
        for j in range(i+1,n):
            if dot(pts[i],pts[j])==0: A[i].add(j);A[j].add(i)
    return pts,A,absol
def deletion(A,d,k):
    n=len(A)
    deg=[len(a) for a in A]
    def rec(start,D,lost):
        # vertices below `start` not in D are final: they must keep degree >= d
        if len(D)==k:
            return list(D) if all(deg[w]-lost[w]>=d for w in range(n) if w not in D) else None
        for v in range(start,n):
            Dset=set(D)|{v}
            for w in A[v]: lost[w]+=1
            ok=all(deg[w]-lost[w]>=d for w in range(v) if w not in Dset)
            if ok:
                D.append(v)
                r=rec(v+1,D,lost)
                if r: return r
                D.pop()
            for w in A[v]: lost[w]-=1
        return None
    return rec(0,[],[0]*n)
if __name__=="__main__":
    q,d,k=map(int,sys.argv[1:4])
    pts,A,ab=er(q)
    print(len(A),"abs",len(ab),"degs",sorted({len(a) for a in A}))
    D=deletion(A,d,k)
    print("D",D,[pts[i] for i in D] if D else None)

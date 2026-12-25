#!/usr/bin/env python3
"""Independent CNF: n-vertex graph, every edge has 1..k common neighbours, >=E edges.
Per-edge: common-neighbour vars m(uv,w)=e(uw)&e(vw); e(uv)-> OR m; totalizer at-most-k conditioned on e(uv).
Global >=E: Batcher odd-even merge sorting network (outputs->inputs direction).
Symmetry: case split on max degree D: deg(0)=D, N(0)={1..D}, all deg<=D, degrees non-increasing within
{1..D} and within {D+1..n-1} (exact unary degrees via full bidirectional sorting networks).
Usage: myenc.py n k E D out.cnf"""
import sys, itertools
n,k,E,D,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
nv=0; cls=[]
def new():
    global nv; nv+=1; return nv
e={}
for u in range(n):
    for v in range(u+1,n):
        e[(u,v)]=e[(v,u)]=new()
TRUE=new(); cls.append([TRUE]); FALSE=-TRUE


def batcher_pairs(p):
    """comparator list of Batcher odd-even mergesort on p=2^r wires (recursive)."""
    pairs=[]
    def merge(lo, cnt, r):
        step=r*2
        if step < cnt:
            merge(lo, cnt, step); merge(lo+r, cnt, step)
            for i in range(lo+r, lo+cnt-r, step): pairs.append((i, i+r))
        else:
            pairs.append((lo, lo+r))
    def sort(lo, cnt):
        if cnt>1:
            m=cnt//2; sort(lo,m); sort(lo+m,m); merge(lo,cnt,1)
    sort(0,p); return pairs

def oe_sort(lits, full):
    """Batcher odd-even merge sort, descending output (out[0] = OR ...). full=True -> exact (both directions);
    else only out->in direction (out[j] true implies >= j+1 inputs true)."""
    L=len(lits); p=1
    while p<L: p*=2
    w=list(lits)+[FALSE]*(p-L)
    def comp(i,j):
        a,b=w[i],w[j]
        if a==FALSE: w[i],w[j]=b,FALSE; return
        if b==FALSE: return
        hi,lo=new(),new()
        cls.append([-hi,a,b]); cls.append([-lo,a]); cls.append([-lo,b])
        if full:
            cls.append([hi,-a]); cls.append([hi,-b]); cls.append([lo,-a,-b])
        w[i],w[j]=hi,lo
    for (a,b) in batcher_pairs(p):
        comp(a,b)
    return w[:L]

def totalizer_atleast(lits):
    """returns R with R[j] true whenever >= j+1 inputs true (input->output direction)."""
    if len(lits)==1: return [lits[0]]
    h=len(lits)//2
    A=totalizer_atleast(lits[:h]); B=totalizer_atleast(lits[h:])
    R=[new() for _ in range(len(A)+len(B))]
    for a in range(len(A)+1):
        for b in range(len(B)+1):
            if a+b==0: continue
            c=[R[a+b-1]]
            if a>0: c.append(-A[a-1])
            if b>0: c.append(-B[b-1])
            cls.append(c)
    return R

for u in range(n):
    for v in range(u+1,n):
        ms=[]
        for w in range(n):
            if w in (u,v): continue
            m=new(); ms.append(m)
            cls.append([-m,e[(u,w)]]); cls.append([-m,e[(v,w)]]); cls.append([m,-e[(u,w)],-e[(v,w)]])
        cls.append([-e[(u,v)]]+ms)
        if k < len(ms):
            R=totalizer_atleast(ms)
            cls.append([-e[(u,v)],-R[k]])

allE=[e[(u,v)] for u in range(n) for v in range(u+1,n)]
S=oe_sort(allE, False)
cls.append([S[E-1]])

deg=[]
for v in range(n):
    row=[e[(v,w)] for w in range(n) if w!=v]
    deg.append(oe_sort(row, True))
# N(0) = {1..D}
for w in range(1,n):
    cls.append([e[(0,w)]] if w<=D else [-e[(0,w)]])
for v in range(n):
    if D < n-1: cls.append([-deg[v][D]])
for blk in (range(1,D+1), range(D+1,n)):
    b=list(blk)
    for i,j in zip(b,b[1:]):
        for t in range(n-1): cls.append([-deg[j][t],deg[i][t]])
with open(out,'w') as f:
    f.write(f"p cnf {nv} {len(cls)}\n")
    for c in cls: f.write(" ".join(map(str,c))+" 0\n")
with open(out+'.map','w') as f:
    for u in range(n):
        for v in range(u+1,n): f.write(f"{u} {v} {e[(u,v)]}\n")

#!/usr/bin/env python3
"""Reviewer's independent encoding (written from scratch).
enc.py n E D TYPE out.cnf
  Graph on n vertices with >= E edges, every edge in 1..2 triangles.
  Vertex 0 has max degree D, N(0) = {1..D}.
  TYPE = 'none' or a graph6/edge-list spec 'a-b,c-d,...' for G[N(0)] on vertices 1..D (fixed exactly).
  Symmetry breaking (sound): non-neighbours D+1..n-1 of vertex 0 are interchangeable, so impose
  deg(D+1) >= deg(D+2) >= ... >= deg(n-1) via unary degree counters.
Triangle constraints: direct. edge ij -> OR_w (e_iw & e_jw) ; and for each triple of w's,
  NOT(e_ij & t_ijw1 & t_ijw2 & t_ijw3)  where t_ijw <-> e_iw & e_jw.
Cardinalities via pysat.card (totalizer for edge count, seqcounter for degrees).
"""
import sys, itertools
from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
n,E,D=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); TYPE=sys.argv[4]; out=sys.argv[5]
pool=IDPool(); cnf=CNF()
def ev(i,j):
    if i>j: i,j=j,i
    return pool.id(('e',i,j))
for i in range(n):
    for j in range(i+1,n): ev(i,j)
def tv(i,j,w):
    if i>j: i,j=j,i
    return pool.id(('t',i,j,w))
for i in range(n):
    for j in range(i+1,n):
        ts=[]
        for w in range(n):
            if w in (i,j): continue
            t=tv(i,j,w); ts.append(t)
            cnf.append([-t,ev(i,w)]); cnf.append([-t,ev(j,w)]); cnf.append([t,-ev(i,w),-ev(j,w)])
        cnf.append([-ev(i,j)]+ts)
        for a,b,c in itertools.combinations(ts,3):
            cnf.append([-ev(i,j),-a,-b,-c])
alle=[ev(i,j) for i in range(n) for j in range(i+1,n)]
r=CardEnc.atleast(alle,bound=E,vpool=pool,encoding=EncType.totalizer); cnf.extend(r.clauses)
for j in range(1,n): cnf.append([ev(0,j)] if j<=D else [-ev(0,j)])
for v in range(1,n):
    r=CardEnc.atmost([ev(v,u) for u in range(n) if u!=v],bound=D,vpool=pool,encoding=EncType.seqcounter); cnf.extend(r.clauses)
# degree ordering among non-neighbours of 0: unary counters  d[v][k] <-> deg(v) >= k (we only need -> direction for ordering)
# build exact unary representation via sorting with a simple sequential (totalizer-like) count.
def unary(lits,tag):
    # returns u[1..m] with u[k] <-> (#true lits >= k), full equivalence, via iterative DP
    prev=[]  # prev[k-1] <-> at least k among processed
    for x in lits:
        cur=[]
        for k in range(1,len(prev)+2):
            c=pool.id(('u',tag,len(prev),k))
            a=prev[k-1] if k-1<len(prev) else None   # at least k among previous
            b=prev[k-2] if k>=2 else True            # at least k-1 among previous
            # c <-> a or (b and x)
            if a is not None: cnf.append([-a,c])
            if b is True: cnf.append([-x,c])
            else: cnf.append([-b,-x,c])
            cl=[-c,x]+([a] if a is not None else []); cnf.append(cl)
            if b is not True: cnf.append([-c,b]+([a] if a is not None else []))
            cur.append(c)
        prev=cur
    return prev
U={}
for v in range(D+1,n):
    U[v]=unary([ev(v,u) for u in range(n) if u!=v],v)
for v in range(D+1,n-1):
    a,b=U[v],U[v+1]
    for k in range(len(b)):  # deg(v+1)>=k+1 -> deg(v)>=k+1
        cnf.append([-b[k],a[k]])
if TYPE!='none':
    es=set()
    if TYPE:
        for p in TYPE.split(','):
            a,b=map(int,p.split('-')); es.add((min(a,b),max(a,b)))
    for i in range(1,D+1):
        for j in range(i+1,D+1):
            cnf.append([ev(i,j)] if (i,j) in es else [-ev(i,j)])
cnf.to_file(out)

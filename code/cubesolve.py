# cubesolve.py n k E D nworkers out.jsonl : case D of enc80b (vertex 0 has max degree D, N(0)={1..D}), split by the
# isomorphism type of the graph induced on N(0) (min degree >= 1, max degree <= k, since edge 0v is in 1..k triangles),
# types from nauty geng -d1 -Dk D. One labelling per type suffices (encoding symmetric under permutations of 1..D).
# Each cube = unit assumptions on the edges among 1..D; solved incrementally with CaDiCaL 1.9.5 (pysat).
import sys, subprocess, json, time, os
from multiprocessing import Pool
n,k,E,D,W,out=map(str,sys.argv[1:7]); n,k,E,D,W=int(n),int(k),int(E),int(D),int(W)
GENG=os.path.expanduser('~/w/80/tools/nautysrc/pynauty-2.8.8.1/src/nauty2_8_8/geng')
eid={}; c=0
for i in range(n):
    for j in range(i+1,n): c+=1; eid[(i,j)]=c
def g6edges(s):
    s=s.strip(); m=ord(s[0])-63; bits=[]
    for ch in s[1:]:
        x=ord(ch)-63; bits+=[(x>>(5-t))&1 for t in range(6)]
    E_=[]; p=0
    for j in range(1,m):
        for i in range(j):
            if bits[p]: E_.append((i,j))
            p+=1
    return m,E_
types=subprocess.run([GENG,'-q','-d1','-D%d'%k,str(D)],capture_output=True,text=True,check=True).stdout.split()
base='/tmp/base_n%d_k%d_E%d_D%d.cnf'%(n,k,E,D)
subprocess.run(['python3','enc80b.py',str(n),str(k),str(E),str(D),base],check=True)
def cubes(ti):
    m,ed=g6edges(types[ti]); assert m==D; S=set((a+1,b+1) for a,b in ed)
    return [eid[(i,j)] if (i,j) in S else -eid[(i,j)] for i in range(1,D+1) for j in range(i+1,D+1)]
def work(w):
    from pysat.formula import CNF
    from pysat.solvers import Solver
    s=Solver(name='cadical195',bootstrap_with=CNF(from_file=base).clauses); res=[]
    for ti in range(w,len(types),W):
        t=time.time(); r=s.solve(assumptions=cubes(ti))
        res.append(dict(D=D,type=ti,g6=types[ti],sat=r,sec=round(time.time()-t,2)))
        if r:
            M=set(l for l in s.get_model() if l>0); res[-1]['edges']=[p for p,v in eid.items() if v in M]
            break
    return res
t0=time.time()
with Pool(W) as P: R=sum(P.map(work,range(W)),[])
with open(out,'a') as f:
    for r in R: f.write(json.dumps(r)+'\n')
print('n=%d k=%d E=%d D=%d types=%d solved=%d SAT=%d time=%.0fs'%(n,k,E,D,len(types),len(R),sum(r['sat'] for r in R),time.time()-t0))

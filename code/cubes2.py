# cubes2.py n k E D outdir : for k=2, split case D (vertex 0 of max degree D, N(0)={1..D}) by the isomorphism type
# of the graph induced on N(0). Each v in N(0) has 1..k neighbours inside N(0) (edge 0v lies in 1..k triangles),
# so for k=2 the induced graph is a disjoint union of paths (>=2 vertices) and cycles (>=3). One labelling per type
# suffices because the encoding is symmetric under permutations of 1..D. Writes base CNF + unit clauses per cube.
import sys, subprocess, os
n,k,E,D,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
assert k==2
def parts(m, mn=2):
    if m==0: yield []; return
    for s in range(mn, m+1):
        for r in parts(m-s, s): yield [s]+r
types=[]
for p in parts(D):
    # each part of size s is a path P_s or (s>=3) a cycle C_s; avoid duplicate multisets
    def choose(i):
        if i==len(p): yield []; return
        for kind in (['P','C'] if p[i]>=3 else ['P']):
            for r in choose(i+1): yield [(p[i],kind)]+r
    for c in choose(0):
        t=tuple(sorted(c))
        if t not in types: types.append(t)
eid={}; c=0
for i in range(n):
    for j in range(i+1,n): c+=1; eid[(i,j)]=c
os.makedirs(out,exist_ok=True)
base=f'{out}/base_n{n}_k{k}_E{E}_D{D}.cnf'
subprocess.run(['python3','enc80b.py',str(n),str(k),str(E),str(D),base],check=True)
hdr,*body=open(base).read().split('\n',1); _,_,nv,nc=hdr.split()
for ti,t in enumerate(types):
    edges=set(); v=1
    for s,kind in t:
        vs=list(range(v,v+s)); v+=s
        for a,b in zip(vs,vs[1:]): edges.add((a,b))
        if kind=='C': edges.add((vs[0],vs[-1]))
    units=[]
    for i in range(1,D+1):
        for j in range(i+1,D+1): units.append(eid[(i,j)] if (i,j) in edges else -eid[(i,j)])
    with open(f'{out}/cube_D{D}_{ti:03d}.cnf','w') as f:
        f.write(f'p cnf {nv} {int(nc)+len(units)}\n'+body[0]+''.join(f'{u} 0\n' for u in units))
    print(ti,t)

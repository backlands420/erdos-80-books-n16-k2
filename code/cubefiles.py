# cubefiles.py n k E D outdir : writes one CNF per isomorphism type of the graph induced on N(0) (nauty geng -d1 -Dk D),
# for case D of enc80b (vertex 0 of maximum degree D, N(0) = {1..D}); each = base CNF + units fixing edges among 1..D.
import sys, subprocess, os
n,k,E,D,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
GENG=os.path.expanduser('~/w/80/tools/nautysrc/pynauty-2.8.8.1/src/nauty2_8_8/geng')
eid={}; c=0
for i in range(n):
    for j in range(i+1,n): c+=1; eid[(i,j)]=c
def g6edges(s):
    m=ord(s[0])-63; bits=[]
    for ch in s[1:]:
        x=ord(ch)-63; bits+=[(x>>(5-t))&1 for t in range(6)]
    E_=[]; p=0
    for j in range(1,m):
        for i in range(j):
            if bits[p]: E_.append((i,j))
            p+=1
    return m,E_
types=subprocess.run([GENG,'-q','-d1','-D%d'%k,str(D)],capture_output=True,text=True,check=True).stdout.split()
os.makedirs(out,exist_ok=True); base=f'{out}/base_D{D}.cnf'
subprocess.run(['python3','enc80b.py',str(n),str(k),str(E),str(D),base],check=True)
hdr,body=open(base).read().split('\n',1); _,_,nv,nc=hdr.split()
for ti,g in enumerate(types):
    m,ed=g6edges(g); S=set((a+1,b+1) for a,b in ed)
    units=[eid[(i,j)] if (i,j) in S else -eid[(i,j)] for i in range(1,D+1) for j in range(i+1,D+1)]
    with open(f'{out}/cube_D{D}_{ti:05d}.cnf','w') as f:
        f.write(f'p cnf {nv} {int(nc)+len(units)}\n'+body+''.join(f'{u} 0\n' for u in units))
open(f'{out}/types_D{D}.g6','w').write('\n'.join(types)+'\n')
print(D,len(types))

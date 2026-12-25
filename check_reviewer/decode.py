# decode kissat model: variables 1..C(n,2) are e(i,j) in lexicographic order (IDPool assigns in creation order)
import sys,itertools
n=int(sys.argv[1]); lits=set()
for line in open(sys.argv[2]):
    if line.startswith('v'): lits|=set(int(x) for x in line.split()[1:])
edges=[]; c=0
for i in range(n):
    for j in range(i+1,n):
        c+=1
        if c in lits: edges.append((i,j))
adj={v:set() for v in range(n)}
for a,b in edges: adj[a].add(b); adj[b].add(a)
t=[len(adj[a]&adj[b]) for a,b in edges]
print(len(edges),'edges; tri/edge',min(t),max(t),'degs',[len(adj[v]) for v in range(n)])

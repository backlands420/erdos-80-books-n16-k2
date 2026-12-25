# enumerate isomorphism types of graphs on D vertices with all degrees in {1,2} (disjoint unions of paths>=2, cycles>=3)
# print one labelled representative on vertices 1..D per type as edge list; cross-check count with geng.
import sys, itertools, networkx as nx
D=int(sys.argv[1])
def comps(m, mink=(2,'P')):
    order=lambda c:(c[0],c[1])
    if m==0: yield []; return
    for s in range(2,m+1):
        for kind in ('P','C'):
            if kind=='C' and s<3: continue
            if (s,kind)<mink: continue
            for rest in comps(m-s,(s,kind)): yield [(s,kind)]+rest
out=[]
for t in comps(D):
    es=[]; v=1
    for s,kind in t:
        vs=list(range(v,v+s)); v+=s
        es+=list(zip(vs,vs[1:]))
        if kind=='C': es.append((vs[0],vs[-1]))
    out.append((t,es))
gs=[nx.Graph(es) for t,es in out]
for a,b in itertools.combinations(range(len(gs)),2): assert not nx.is_isomorphic(gs[a],gs[b])
for g in gs: assert set(dict(g.degree()).values())<= {1,2} and g.number_of_nodes()==D
for t,es in out: print(''.join(f'{s}{k}' for s,k in t), ','.join(f'{a}-{b}' for a,b in es))

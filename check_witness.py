# Standard library only: checks the 57-edge witness (simple graph on 16 vertices, every edge in 1 or 2 triangles).
import json
W=json.load(open('witness_n16_k2.json')); n=W['n']; E=[tuple(e) for e in W['edges']]
assert len(set(map(frozenset,E)))==len(E)==57 and all(0<=u<n and 0<=v<n and u!=v for u,v in E)
A=[[0]*n for _ in range(n)]
for u,v in E: A[u][v]=A[v][u]=1
assert all(1<=sum(A[u][w] and A[v][w] for w in range(n))<=2 for u,v in E)
print('witness OK: 57 edges, every edge in 1 or 2 triangles, so M_2(16) >= 57')

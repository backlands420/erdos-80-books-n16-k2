# M_2(n) by brute force over geng output (graph6 on stdin)
import sys
def g6(s):
    m=ord(s[0])-63; bits=[]
    for ch in s[1:]:
        x=ord(ch)-63; bits+=[(x>>(5-t))&1 for t in range(6)]
    E=[];p=0
    for j in range(1,m):
        for i in range(j):
            if bits[p]: E.append((i,j))
            p+=1
    return m,E
best=-1
for line in sys.stdin:
    m,E=g6(line.strip())
    if len(E)<=best: continue
    adj=[0]*m
    for a,b in E: adj[a]|=1<<b; adj[b]|=1<<a
    if all(1<=bin(adj[a]&adj[b]).count('1')<=2 for a,b in E): best=len(E)
print(best)

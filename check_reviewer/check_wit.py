import json, sys
claims = {12:{5:48,6:54,7:55},
13:dict(enumerate([30,39,45,53,56,60,63,66,70,72,78],1)),
14:dict(enumerate([36,44,52,60,65,66,71,75,78,84,84,91],1)),
15:dict(enumerate([45,51,60,66,75,75,79,84,90,91,96,98,105],1))}
seen=set(); bad=0
for line in open('/tmp/rev80/witnesses.jsonl'):
    w=json.loads(line); n=w['n']; k=w['k']; E=w['edges']
    ok=True; msgs=[]
    adj=[[0]*n for _ in range(n)]; es=set()
    for e in E:
        if len(e)!=2: ok=False; msgs.append('badlen')
        u,v=e
        if not(isinstance(u,int) and isinstance(v,int) and 0<=u<n and 0<=v<n and u!=v): ok=False; msgs.append(f'bad pair {e}'); continue
        key=(min(u,v),max(u,v))
        if key in es: ok=False; msgs.append(f'dup {e}')
        es.add(key); adj[u][v]=adj[v][u]=1
    m=len(es)
    if m!=claims[n][k]: ok=False; msgs.append(f'count {m} vs claim {claims[n][k]}')
    if w['edges_count']!=m: msgs.append('edges_count field mismatch')
    tmin=10**9; tmax=-1
    for (u,v) in es:
        t=sum(1 for x in range(n) if adj[u][x] and adj[v][x])
        tmin=min(tmin,t); tmax=max(tmax,t)
    if tmin<1 or tmax>k: ok=False; msgs.append(f'tri range {tmin}..{tmax}')
    seen.add((n,k))
    print(n,k,m,'tri',tmin,tmax,'OK' if ok else 'FAIL',msgs)
    bad+= not ok
missing=[(n,k) for n in claims for k in claims[n] if (n,k) not in seen]
print('missing',missing,'bad',bad)

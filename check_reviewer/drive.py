#!/usr/bin/env python3
"""drive.py n k E [solver] [timeout]: SAT iff some max-degree case D is SAT. Verifies SAT models independently."""
import sys, subprocess, time, os, math
n,k,E=map(int,sys.argv[1:4]); solver=sys.argv[4] if len(sys.argv)>4 else 'kissat'; to=int(sys.argv[5]) if len(sys.argv)>5 else 1500
bins={'kissat':'/root/w/80/tools/kissat','cadical':'/root/w/80/tools/cadical'}
os.makedirs('/tmp/rev80/mine/cnf',exist_ok=True)
def verify(model,mp):
    adj=[[0]*n for _ in range(n)]; m=0
    for (u,v,var) in mp:
        if model.get(var,False): adj[u][v]=adj[v][u]=1; m+=1
    ts=[sum(adj[u][w]&adj[v][w] for w in range(n)) for (u,v,var) in mp if adj[u][v]]
    return m, min(ts), max(ts)
res=[]; overall='UNSAT'; T0=time.time()
Ds=list(range(math.ceil(2*E/n), n))
for D in reversed(Ds):
    f=f'/tmp/rev80/mine/cnf/my_n{n}_k{k}_E{E}_D{D}.cnf'
    subprocess.run(['python3','/tmp/rev80/mine/myenc.py',str(n),str(k),str(E),str(D),f],check=True)
    t=time.time()
    p=subprocess.run(['timeout',str(to),bins[solver]]+(['-q'] if solver=='kissat' else ['-q']) +[f],capture_output=True,text=True)
    dt=time.time()-t
    st={10:'SAT',20:'UNSAT'}.get(p.returncode,f'TIMEOUT/rc{p.returncode}')
    info=''
    if st=='SAT':
        model={}
        for line in p.stdout.splitlines():
            if line.startswith('v'):
                for x in line.split()[1:]:
                    x=int(x)
                    if x: model[abs(x)]=x>0
        mp=[tuple(map(int,l.split())) for l in open(f+'.map')]
        m,tmin,tmax=verify(model,mp)
        ok = m>=E and tmin>=1 and tmax<=k
        info=f' verified m={m} tri={tmin}..{tmax} {"OK" if ok else "BAD-MODEL"}'
        if not ok: st='BADMODEL'
    res.append(f'D={D}:{st}:{dt:.1f}s{info}')
    os.remove(f)
    if st=='SAT': overall='SAT'; break
    if st!='UNSAT': overall='UNKNOWN'
print(f'n={n} k={k} E={E} {solver} => {overall} total {time.time()-T0:.1f}s | '+' '.join(res), flush=True)

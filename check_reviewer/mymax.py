# feasibility of (n,E) via enc.py, union over D and N(0)-types; solver cadical via pysat
import sys, subprocess, math
from pysat.formula import CNF
from pysat.solvers import Solver
n=int(sys.argv[1]); Es=list(map(int,sys.argv[2:]))
for E in Es:
    sat=False
    for D in range(max(1,math.ceil(2*E/n)), n):
        types=subprocess.run(['python3','gtypes.py',str(D)],capture_output=True,text=True).stdout.splitlines() if D>=2 else []
        for t in types:
            name,spec=t.split(' ',1)
            f=f'/tmp/rev80/mine/cnf/small_{n}_{E}_{D}.cnf'
            subprocess.run(['python3','enc.py',str(n),str(E),str(D),spec,f],check=True)
            with Solver(name='cadical195',bootstrap_with=CNF(from_file=f).clauses) as s:
                if s.solve(): sat=True; break
        if sat: break
    print(f'n={n} E={E} {"SAT" if sat else "UNSAT"}',flush=True)

#!/usr/bin/env python3
"""CNF for: graph on n vertices, every edge in >=1 and <=k triangles, >= E edges.
Usage: enc80.py n k E out.cnf   (writes var map to out.cnf.map)
Symmetry breaking: adjacent-row lexicographic order (Codish-Miller-Prosser-Stuckey sb_l):
for i = 0..n-2, row i without columns i,i+1  >=lex  row i+1 without columns i,i+1.
"""
import sys, itertools

n, k, E, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
nv = 0
cls = []
def new():
    global nv
    nv += 1
    return nv

X = {}
for u, v in itertools.combinations(range(n), 2):
    X[(u, v)] = X[(v, u)] = new()
def x(u, v): return X[(u, v)]

T = {}
for a, b, c in itertools.combinations(range(n), 3):
    t = new(); T[(a, b, c)] = t
    cls.append([-t, x(a, b)]); cls.append([-t, x(a, c)]); cls.append([-t, x(b, c)])
    cls.append([t, -x(a, b), -x(a, c), -x(b, c)])
def tri(a, b, c): return T[tuple(sorted((a, b, c)))]

def atmost_seq(lits, m):
    """Sinz sequential counter: sum(lits) <= m."""
    L = len(lits)
    if m >= L: return
    if m == 0:
        for l in lits: cls.append([-l])
        return
    s = [[new() for _ in range(m)] for _ in range(L - 1)]
    cls.append([-lits[0], s[0][0]])
    for j in range(1, m): cls.append([-s[0][j]])
    for i in range(1, L - 1):
        cls.append([-lits[i], s[i][0]]); cls.append([-s[i - 1][0], s[i][0]])
        for j in range(1, m):
            cls.append([-lits[i], -s[i - 1][j - 1], s[i][j]]); cls.append([-s[i - 1][j], s[i][j]])
        cls.append([-lits[i], -s[i - 1][m - 1]])
    cls.append([-lits[L - 1], -s[L - 2][m - 1]])

for u, v in itertools.combinations(range(n), 2):
    ts = [tri(u, v, w) for w in range(n) if w != u and w != v]
    cls.append([-x(u, v)] + ts)          # every edge in a triangle
    atmost_seq(ts, k)                     # in at most k triangles

# at least E edges: totalizer, output o[j] true iff count >= j+1 (we only need the "->" direction)
def totalizer(lits, cap):
    """O[j] true implies at least j+1 of lits are true (one direction suffices for a lower bound)."""
    if len(lits) == 1: return [lits[0]]
    h = len(lits) // 2
    A = totalizer(lits[:h], cap); B = totalizer(lits[h:], cap)
    m = min(cap, len(A) + len(B))
    O = [new() for _ in range(m)]
    # simpler correct form: O[j] -> for every a in 0..j+1 : (A>=a+1) or (B>=j+1-a)
    for j in range(m):
        for a in range(0, j + 2):
            b = j + 1 - a
            c = [-O[j]]
            if a + 1 <= len(A): c.append(A[a])
            if b == 0: continue
            if b <= len(B): c.append(B[b - 1])
            cls.append(c)
    return O

edges = [x(u, v) for u, v in itertools.combinations(range(n), 2)]
O = totalizer(edges, E)
cls.append([O[E - 1]])

# adjacent-row lex symmetry breaking: row_i >=lex row_{i+1} on columns j not in {i,i+1}
def lex_geq(a, b):
    """a, b lists of literals; enforce a >=lex b."""
    eq = None  # literal 'all previous equal'
    for idx, (p, q) in enumerate(zip(a, b)):
        # if prefix equal then p >= q  i.e. not(!p & q)
        if eq is None: cls.append([p, -q])
        else: cls.append([-eq, p, -q])
        if idx == len(a) - 1: break
        e2 = new()
        # e2 -> eq & (p == q)
        if eq is not None: cls.append([-e2, eq])
        cls.append([-e2, -p, q]); cls.append([-e2, p, -q])
        # (eq & p==q) -> e2
        base = [] if eq is None else [-eq]
        cls.append(base + [e2, -p, -q]); cls.append(base + [e2, p, q])
        eq = e2

for i in range(n - 1):
    cols = [j for j in range(n) if j != i and j != i + 1]
    lex_geq([x(i, j) for j in cols], [x(i + 1, j) for j in cols])

with open(out, 'w') as f:
    f.write(f"p cnf {nv} {len(cls)}\n")
    for c in cls: f.write(" ".join(map(str, c)) + " 0\n")
with open(out + '.map', 'w') as f:
    for u, v in itertools.combinations(range(n), 2): f.write(f"{u} {v} {x(u, v)}\n")
print(f"n={n} k={k} E={E} vars={nv} clauses={len(cls)}", file=sys.stderr)

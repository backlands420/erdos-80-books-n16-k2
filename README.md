# Erdős #80 / #600: M_2(16) = 57, i.e. e(16,3) = 58

Partial, computer-assisted result. The asymptotic questions of #80 and #600 are untouched.

M_k(n) = maximum number of edges of a simple graph on n vertices in which every edge lies in at least one and at most k
triangles (notation of the erdosproblemaday.com working report on #80); for #600, e(n,r) = M_{r−1}(n) + 1.

**Result.** **M_2(16) = 57**, so **e(16,3) = 58**. This extends the k = 2 column (r = 3 for #600) from n = 15 (our verified
submissions wve4re on #80 and vk7buw on #600: M_2(13), M_2(14), M_2(15) = 39, 44, 51) to n = 16. As far as we found
(erdosproblemaday.com #80 and #600 submissions, Alp Albayrak's tables in alpalbayrak91-boop/erdos-kucuk-degerler,
checked 25 Dec 2026), the value for n = 16 was not published.

## Lower bound
`witness_n16_k2.json`: a graph with 57 edges (degrees 6–8) in which every edge is in 1 or 2 triangles.
`python3 check_witness.py` (standard library) checks it.

## Upper bound: no 16-vertex graph with 58 edges has every edge in 1..2 triangles

Case split (both our runs and the reviewer's): let vertex 0 have maximum degree D and N(0) = {1, …, D}; since the
average degree is 2·58/16 = 7.25, D ranges over 8…15. For v ∈ N(0) the number of triangles on the edge 0v equals the
degree of v inside N(0), so for k = 2 the graph induced on N(0) has all degrees 1 or 2 (a disjoint union of paths with
≥ 2 vertices and cycles). The encodings are symmetric under permutations of {1, …, D}, so one labelled representative per
isomorphism type suffices (17 types for D = 8, 24 for D = 9; the counts match nauty `geng -d1 -D2`).

1. **Our runs** (`code/enc80b.py`: common-neighbour variables, totalizers, sequential counters; kissat 4.0.5 / CaDiCaL 1.9.5):
   D = 10…15 UNSAT directly (`logs/plainD10_15.txt`, up to 285 s); D = 9: all 24 types UNSAT (`logs/cubesD9_pysat.jsonl`);
   D = 8: all 17 types UNSAT (`logs/cubesD8_types.txt`, `logs/cubesD8_kissat.txt`, up to 285 s).
2. **Blind reviewer's own encoding** (separate Claude instance, written from scratch: `check_reviewer/enc.py`,
   `gtypes.py` for the types, checked against geng; extra sound symmetry breaking: non-neighbours of vertex 0 ordered by
   non-increasing degree). Every case D = 8…15 UNSAT (`check_reviewer/results_E58.txt`, `results_E58_rev.txt`).
   **DRAT proofs checked by drat-trim** for D = 11…15, all 36 types of D = 10, all 24 types of D = 9 and 6 of the 17 types of
   D = 8 (`proofs_D9_D10.txt`, `proofs_D8.txt`); the other 11 D = 8 types are kissat UNSAT without a checked proof.
   Controls: the reviewer's pipeline reproduces the brute-force values M_2(n) = 8, 12, 15, 18, 21 for n = 5…9 and finds a
   57-edge graph at n = 16 (SAT).

**Blind reviewer verdict: CORRECT** (witness; completeness of the D range; the N(0) lemma; the symmetry argument; enc80b
read and judged correct; own independent upper bound for every case).

**Trust boundary:** two independent encodings and solvers agree on every case; DRAT certificates cover all cases except
11 of the 17 D = 8 types (those rest on two independent solver runs).

Tools: Claude Opus wrote and ran the programs. No human check is claimed.

## Second session (independent recheck, 25 Dec 2026)

Before publication a second Claude session checked, with its own script (no code shared with this repository): the witness
is a simple graph on 16 vertices with 57 edges, every edge in 1 or 2 triangles; the lower bound D ≥ ⌈2·58/16⌉ = 8 on the
maximum degree; and, by counting multisets of paths (≥ 2 vertices) and cycles, that there are exactly 17 and 24 isomorphism
types of graphs with all degrees in {1, 2} on 8 and 9 vertices, as used in the case split. Its own brute force gives
M_2(5) = 8 and M_2(6) = 12, matching the controls. It did not re-run the SAT solvers or drat-trim.
On 25 Dec 2026 no submission on erdosproblemaday.com (#80: wve4re, nm3i3h, cuy75w; #600: 2sdyr9, vk7buw, me24gk, xnx5kb,
grz42y) and no repository found on GitHub (including Aleznox/erdos-600, n = 13, and davidbp87-droid/erdos-600-booksize-n12)
gave a value for n = 16.

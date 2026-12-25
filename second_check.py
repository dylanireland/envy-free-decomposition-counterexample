"""Second check for "Envy-free decompositions of random assignments need not exist".
Python 3, standard library only.  Does not read example.json and shares no code with verify.py.

1. Builds the example with 19 agents from formulas and checks with fractions that it is bistochastic and SD-envy-free.
2. Finds, from the side of the 14 other agents, every way in which the agents A..E can be served.
3. Solves the linear program "smallest possible value of the largest envy probability among A..E" exactly: 68/135.
4. Lower bound for many agents: builds small rings with random lists, checks SD-envy-freeness and the mean number of envious pairs.
5. Upper bound for all n: maximum entropy decompositions of random SD-envy-free matrices, found by scaling; all envy probabilities are below 1/2 + 1/(2 pi).
"""
import math
import random
import sys
from fractions import Fraction as Fr
from itertools import permutations

TENTH = Fr(1, 10)


def need(ok, text):
    if not ok:
        print("ERROR:", text)
        sys.exit(1)


# ---------------------------------------------------------------- 1. the example
ring = "ABCDE"
low = {"A": {0: 2, 1: 2, 2: 2}, "B": {0: 2, 1: 2, 2: 2}, "C": {0: 2, 1: 4}, "D": {0: 2, 1: 4}, "E": {0: 2, 1: 4}}
high = {"A": {3: 2, 4: 2}, "B": {3: 4}, "C": {3: 4}, "D": {3: 4}, "E": {3: 2, 4: 2}}
wish = {"A": {"B": 1, "C": 0, "D": 0}, "B": {"C": 0, "D": 0, "E": 0}, "C": {"A": 1, "B": 1},
        "D": {"A": 2, "B": 1, "E": 0}, "E": {"B": 2, "C": 0}}
row = {}
pref = {}
for X in ring:
    row[X] = {(X, i): s * TENTH for part in (low[X], high[X]) for i, s in part.items()}
    own_good = [(X, i) for i in low[X] if i > 0]
    own_high = [(X, i) for i in high[X]]
    others_high = [(Y, i) for Y in wish[X] for i in high[Y]]
    before = [(Y, i) for Y, w in wish[X].items() for i in low[Y] if i != w]
    behind = [(Y, w) for Y, w in wish[X].items()]
    if X == "C":
        pref[X] = own_high + before + [(X, 0)] + behind + own_good
    else:
        pref[X] = own_good + others_high + own_high + before + [(X, 0)] + behind
helpers = []
for k, X in enumerate(ring):
    Y = ring[(k + 1) % 5]
    block = {(X, i): s for i, s in high[X].items()}
    block.update({(Y, i): s for i, s in low[Y].items()})
    size = len(block) - 1
    for h in range(size):
        name = "%s%s%d" % (X, Y, h)
        helpers.append(name)
        row[name] = {o: (1 - s * TENTH) / size for o, s in block.items()}
        pref[name] = sorted(block, key=lambda o: (o[1] >= 3, o[1]))
objects = sorted({o for r in row.values() for o in r})
agents = list(ring) + helpers
need(len(agents) == 19 and len(objects) == 19, "size")
for o in objects:
    need(sum(row[a].get(o, 0) for a in agents) == 1, "column")
for a in agents:
    need(sum(row[a].values()) == 1, "row")
    rest = [o for o in objects if o not in pref[a]]
    random.seed(len(rest))
    random.shuffle(rest)
    pref[a] = pref[a] + rest
    need(sorted(pref[a]) == objects, "preference list")
    for b in agents:
        mine = theirs = Fr(0)
        for o in pref[a]:
            mine += row[a].get(o, 0)
            theirs += row[b].get(o, 0)
            need(mine >= theirs, "SD-envy-free: %s %s" % (a, b))
print("example: 19 agents, bistochastic and SD-envy-free")

# ---------------------------------------------------------------- 2. what is left for A..E
number = {o: k for k, o in enumerate(objects)}
covered = {0}
for h in helpers:
    covered = {c | 1 << number[o] for c in covered for o in row[h] if not c >> number[o] & 1}
served = []
for c in covered:
    left = [o for o in objects if not c >> number[o] & 1]
    for p in permutations(left):
        if all(o in row[X] for X, o in zip(ring, p)):
            served.append(dict(zip(ring, p)))
need(len(served) == 76, "number of ways")
need(sum(all(o[1] < 3 for o in s.values()) for s in served) == 72, "low")
need(sum(all(o[1] >= 3 for o in s.values()) for s in served) == 4, "high")
print("the agents A..E can be served in 76 ways, 72 low and 4 high")

# ---------------------------------------------------------------- 3. exact linear program
place = {X: {o: k for k, o in enumerate(pref[X])} for X in ring}


def envies(X, Y, s):
    return place[X][s[Y]] < place[X][s[X]]


couples = [(X, Y) for X in ring for Y in ring if X != Y]
shares = [(X, o) for X in ring for o in row[X]]
n_rows = len(shares) + len(couples)
columns = []
for s in served:
    columns.append({k: Fr(1) for k, (X, o) in enumerate(shares) if s[X] == o})
    for k, (X, Y) in enumerate(couples):
        if envies(X, Y, s):
            columns[-1][len(shares) + k] = Fr(1)
columns.append({len(shares) + k: Fr(-1) for k in range(len(couples))})          # the largest envy probability v
for k in range(len(couples)):
    columns.append({len(shares) + k: Fr(1)})                                    # slack
right = [row[X][o] for X, o in shares] + [Fr(0)] * len(couples)


def simplex(cost, table, basis, value):
    """least cost; table holds rows as dicts column -> entry, value the basic solution; Bland's rule"""
    while True:
        enter = None
        for j in sorted(cost):
            if j not in basis:
                reduced = cost[j] - sum(cost[basis[i]] * table[i].get(j, 0) for i in range(len(basis)))
                if reduced < 0:
                    enter = j
                    break
        if enter is None:
            return
        best = None
        for i in range(len(basis)):
            t = table[i].get(enter, 0)
            if t > 0 and (best is None or value[i] / t < best[0] or (value[i] / t == best[0] and basis[i] < basis[best[1]])):
                best = (value[i] / t, i)
        need(best is not None, "unbounded")
        i = best[1]
        t = table[i][enter]
        table[i] = {j: e / t for j, e in table[i].items()}
        value[i] /= t
        for k in range(len(basis)):
            if k != i and table[k].get(enter, 0) != 0:
                f = table[k][enter]
                for j, e in table[i].items():
                    v = table[k].get(j, 0) - f * e
                    if v:
                        table[k][j] = v
                    else:
                        table[k].pop(j, None)
                value[k] -= f * value[i]
        basis[i] = enter


table = [dict() for _ in range(n_rows)]
for j, col in enumerate(columns):
    for i, e in col.items():
        table[i][j] = e
total = len(columns)
for i in range(n_rows):
    table[i][total + i] = Fr(1)
basis = [total + i for i in range(n_rows)]
value = list(right)
simplex({j: Fr(1 if j >= total else 0) for j in range(total + n_rows)}, table, basis, value)
need(all(value[i] == 0 for i in range(n_rows) if basis[i] >= total), "phase 1")
for i in range(n_rows):                      # drive the remaining artificial variables out, or drop the redundant row
    if basis[i] >= total:
        j = next((j for j in table[i] if j < total and table[i][j] != 0), None)
        if j is not None:
            t = table[i][j]
            table[i] = {q: e / t for q, e in table[i].items()}
            for k in range(n_rows):
                if k != i and table[k].get(j, 0) != 0:
                    f = table[k][j]
                    for q, e in table[i].items():
                        v = table[k].get(q, 0) - f * e
                        if v:
                            table[k][q] = v
                        else:
                            table[k].pop(q, None)
            basis[i] = j
keep = [i for i in range(n_rows) if basis[i] < total]
table = [{j: e for j, e in table[i].items() if j < total} for i in keep]
value = [value[i] for i in keep]
basis = [basis[i] for i in keep]
simplex({j: Fr(1 if j == len(served) else 0) for j in range(total)}, table, basis, value)
answer = sum(value[i] for i in range(len(basis)) if basis[i] == len(served))
need(answer == Fr(68, 135), "value of the linear program is %s" % answer)
print("smallest possible value of the largest envy probability among A..E:", answer, "> 1/2")

# ---------------------------------------------------------------- 4. rings
random.seed(5)
for m, r in ((1, 5), (2, 6), (3, 6), (4, 7)):
    q = 4 * m
    own = {}
    lists = {}
    for s in range(r):
        own[s] = [("x", s, j) for j in range(m)] + [("y", s, j) for j in range(2 * m)] + [("x", s, j) for j in range(m, 2 * m)]
        lists[s] = []
        far = [t for t in range(r) if (t - s) % r not in (0, 1, r - 1)]
        shuffled = {}
        for t in far:
            first = [("y", t, j) for j in range(2 * m)]
            then = [("x", t, j) for j in range(2 * m)]
            random.shuffle(first)
            random.shuffle(then)
            shuffled[t] = first + then
        for k in range(q):
            lists[s].append(own[s][k])
            lists[s].extend(shuffled[t][k] for t in far)
    supports = [set(own[s]) for s in range(r)]
    supports += [{("y", s, j) for j in range(2 * m)} | {("x", (s + 1) % r, j) for j in range(2 * m)} for s in range(r)]
    for s in range(r):
        count = [0] * len(supports)
        for o in lists[s]:
            for k, S in enumerate(supports):
                count[k] += o in S
            need(count[s] == max(count), "ring is not SD-envy-free")
    # mean of the envy probability when the two objects are independent given the common bit, averaged over all orders of the lists
    mean = Fr(0)
    for k, o in enumerate(own[0]):
        ahead = min(k, 2 * m) if o[0] == "y" else max(0, k - 2 * m)
        mean += Fr(1, q) * Fr(ahead, 2 * m)
    need(mean == Fr(5, 8) - Fr(1, 8 * m), "mean envy in the ring")
print("rings: SD-envy-free, mean envy probability 5/8 - 1/(8m)")

# ---------------------------------------------------------------- 5. maximum entropy
bound = 0.5 + 1 / (2 * math.pi)
random.seed(11)
worst, done = 0.0, 0
for trial in range(60):
    n = random.choice((3, 4, 5))
    perms = list(permutations(range(n)))
    prefs = [random.sample(range(n), n) for _ in range(n)]
    # a random SD-envy-free matrix: probabilistic serial (every agent eats its best object that is left), mixed with the uniform matrix
    P = [[0.0] * n for _ in range(n)]
    left = [1.0] * n
    clock = 0.0
    while clock < 1 - 1e-12:
        eats = [next(o for o in prefs[i] if left[o] > 1e-12) for i in range(n)]
        step = min(left[o] / eats.count(o) for o in set(eats))
        step = min(step, 1 - clock)
        for i in range(n):
            P[i][eats[i]] += step
        for o in set(eats):
            left[o] -= step * eats.count(o)
        clock += step
    eps = random.choice((0.001, 0.05, 0.3))
    P = [[(1 - eps) * x + eps / n for x in r] for r in P]
    W = [[1.0] * n for _ in range(n)]
    for _ in range(4000):
        weight = [math.prod(W[i][p[i]] for i in range(n)) for p in perms]
        z = sum(weight)
        M = [[0.0] * n for _ in range(n)]
        for p, w in zip(perms, weight):
            for i in range(n):
                M[i][p[i]] += w / z
        gap = max(abs(M[i][o] - P[i][o]) for i in range(n) for o in range(n))
        if gap < 1e-9:
            break
        for i in range(n):
            for o in range(n):
                W[i][o] *= (P[i][o] / M[i][o]) ** (1.0 / 2)
    if gap > 1e-6:                           # the scaling has not converged, no test
        continue
    done += 1
    for i in range(n):
        at = {o: k for k, o in enumerate(prefs[i])}
        for j in range(n):
            if i != j:
                e = sum(w for p, w in zip(perms, weight) if at[p[j]] < at[p[i]]) / z
                worst = max(worst, e)
                need(e <= bound + 1e-6, "upper bound violated")
need(done >= 30, "too few tests of the maximum entropy decomposition")
print("maximum entropy: %d random matrices, largest envy probability %.4f, bound %.4f" % (done, worst, bound))
print("CONFIRMED")

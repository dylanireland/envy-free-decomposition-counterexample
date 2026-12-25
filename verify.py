"""Checks for "Envy-free decompositions of random assignments need not exist".  Python 3, standard library only.

Part 1 reads example.json (19 agents, all probabilities in tenths) and checks Theorem 1 with whole numbers.
Part 2 checks the mean and the number of agents in the proof of Theorem 2 (envy probabilities up to 5/8).
Part 3 checks the steps of the proof of Theorem 3 (upper bound 1/2 + 1/(2 pi)) on random examples.
The last line is CONFIRMED, or the program stops with an error."""
import json
import math
import os
import random
from fractions import Fraction
from itertools import product

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "example.json")) as handle:
    data = json.load(handle)


def check(condition, message):
    if not condition:
        raise SystemExit("ERROR: " + message)


# ------------------------------------------------------------------ Part 1: the example
agents = list(data["agents"])
share = {a: data["agents"][a]["shares"] for a in agents}
objects = sorted(set(o for a in agents for o in share[a]))
check(len(agents) == 19 and len(objects) == 19, "there are not 19 agents and 19 objects")
check(all(sum(share[a].values()) == 10 for a in agents), "a row does not add up to 1")
check(all(sum(share[a].get(o, 0) for a in agents) == 10 for o in objects), "a column does not add up to 1")
for a in agents:
    listed = data["agents"][a]["list"]
    check(len(set(listed)) == len(listed) and set(share[a]) <= set(listed), "bad list of " + a)
    for b in agents:
        own = other = 0
        for o in listed:
            own += share[a].get(o, 0)
            other += share[b].get(o, 0)
            check(own >= other, "%s does not dominate %s" % (a, b))
    # all own objects are listed, so the own sum is 1 at the end and the order of the other objects does not matter
print("Theorem 1: the matrix is bistochastic and SD-envy-free, for every order of the objects that are not listed")

five = "ABCDE"
rest = [a for a in agents if a not in five]


def can_be_completed(taken):
    """can the other 14 agents get different objects outside of the set taken, inside their shares?"""
    holder = {}

    def place(a, tried):
        for o in share[a]:
            if o not in taken and o not in tried:
                tried.add(o)
                if o not in holder or place(holder[o], tried):
                    holder[o] = a
                    return True
        return False

    return all(place(a, set()) for a in rest)


cases = []
for bundle in product(*[share[x] for x in five]):
    if len(set(bundle)) == 5 and can_be_completed(set(bundle)):
        cases.append(dict(zip(five, bundle)))
low = [c for c in cases if all(o[1] in "012" for o in c.values())]
high = [c for c in cases if all(o[1] in "34" for o in c.values())]
check(len(low) == 72 and len(high) == 4 and len(cases) == 76, "the five agents are not always all low or all high")
print("Theorem 1: the five agents A..E are always all low (72 cases) or all high (4 cases)")

rank = {a: {o: k for k, o in enumerate(data["agents"][a]["list"])} for a in five}


def envies(x, y, c):
    return rank[x].get(c[y], 99) < rank[x][c[x]]


late = data["late"]
pairs = [(x, y) for x in five for y in late[x]]
check(len(pairs) == 13, "there are not 13 pairs")
for x, y in pairs:
    # envy, or x has x0 and y has the late object: this must depend on the object of x only, and have probability 3/5
    seen = {}
    for c in cases:
        exception = c[x] == x.lower() + "0" and c[y] == late[x][y]
        check(not (exception and envies(x, y, c)), "both events at once")
        seen.setdefault(c[x], set()).add(exception or envies(x, y, c))
    check(all(len(s) == 1 for s in seen.values()), "the envy formula fails")
    check(sum(share[x][o] for o, s in seen.items() if True in s) == 6, "the envy probability is not 3/5 minus the exception")
print("Theorem 1: P(X envies Y) = 3/5 - P(X has x0, Y has the late object) for the 13 pairs")

weight = {(x, y): w for x, y, w in data["certificate"]["weights"]}
potential = data["certificate"]["potentials"]
check(all(w >= 0 for w in weight.values()) and sum(weight.values()) == 27, "bad weights")
for c in cases:
    check(sum(w for (x, y), w in weight.items() if envies(x, y, c)) >= sum(potential[c[x]] for x in five), "the certificate fails")
# Table 3 of the paper: weighted number of envious pairs minus the sum of the values, for a low case (A, B and c, d, e = 1 if C, D, E have c0, d0, e0)
table3 = {(0, 0, 0): lambda c, d: c + d, (0, 0, 1): lambda c, d: 0, (0, 0, 2): lambda c, d: 3 * c + 3 * d,
          (0, 1, 0): lambda c, d: 2 * d, (0, 1, 1): lambda c, d: 1 - c + d, (0, 1, 2): lambda c, d: 2 * c + 4 * d,
          (0, 2, 0): lambda c, d: 2 * c, (0, 2, 1): lambda c, d: 1 + c - d, (0, 2, 2): lambda c, d: 4 * c + 2 * d,
          (1, 0, 0): lambda c, d: 2 - c - d, (1, 0, 1): lambda c, d: 4 - 2 * c - 2 * d, (1, 0, 2): lambda c, d: c + d,
          (1, 1, 0): lambda c, d: 2 - 2 * c, (1, 1, 1): lambda c, d: 5 - 3 * c - d, (1, 1, 2): lambda c, d: 2 * d,
          (1, 2, 0): lambda c, d: 2 - 2 * d, (1, 2, 1): lambda c, d: 5 - c - 3 * d, (1, 2, 2): lambda c, d: 2 * c}
for c in cases:
    gap = sum(w for (x, y), w in weight.items() if envies(x, y, c)) - sum(potential[c[x]] for x in five)
    if c in low:
        flag = {x: int(c[x][1] == "0") for x in "CDE"}
        check(gap == table3[flag["E"], int(c["A"][1]), int(c["B"][1])](flag["C"], flag["D"]), "Table 3")
    else:
        check(gap == 0, "the event high")
mean = Fraction(sum(share[x][o] * potential[o] for x in five for o in share[x]), 10)
check(mean / 27 == Fraction(68, 135) and mean / 27 > Fraction(1, 2), "the bound is not 68/135")
print("Theorem 1: Table 3 is right, and in every decomposition a weighted mean of the 13 envy probabilities is at least", mean / 27)

# ------------------------------------------------------------------ Part 2: many agents
for m in range(1, 41):
    own = ["low"] * m + ["high"] * (2 * m) + ["low"] * m
    slots = ["high"] * (2 * m) + ["low"] * (2 * m)
    total = Fraction(0)
    for k in range(4 * m):
        total += Fraction(1, 4 * m) * Fraction(slots[:k].count(own[k]), 2 * m)
    check(total == Fraction(5, 8) - Fraction(1, 8 * m), "mean envy")
m, r = 5, 3000
delta = 1 / 40
check(math.log(2) + r * math.log(2 * m) < 2 * delta ** 2 * r * (r - 3), "the number of agents is too small for the choice of the lists")
print("Theorem 2: mean 5/8 - 1/(8m); for example m = 5 and r = 3000 (60000 agents) give envy at least %.3f" % (5 / 8 - 1 / (8 * m) - delta))


# ------------------------------------------------------------------ Part 3: the upper bound
def minors(rows, n):
    """M[a][b] = permanent of the rows without the columns a and b, and 0 for a = b"""
    table = {0: 1}
    for row in rows:
        new = {}
        for used, value in table.items():
            for a in range(n):
                if not used >> a & 1:
                    new[used | 1 << a] = new.get(used | 1 << a, 0) + value * row[a]
        table = new
    full = (1 << n) - 1
    return [[0 if a == b else table[full ^ 1 << a ^ 1 << b] for b in range(n)] for a in range(n)]


def form(M, x, y):
    n = len(M)
    return sum(x[a] * M[a][b] * y[b] for a in range(n) for b in range(n))


def positive_semidefinite(S):
    S = [[Fraction(v) for v in row] for row in S]
    n = len(S)
    for k in range(n):
        pivot = next((i for i in range(k, n) if S[i][i] != 0), None)
        if any(S[i][i] < 0 for i in range(k, n)):
            return False
        if pivot is None:
            return all(S[i][j] == 0 for i in range(k, n) for j in range(k, n))
        S[k], S[pivot] = S[pivot], S[k]
        for row in S:
            row[k], row[pivot] = row[pivot], row[k]
        for i in range(k + 1, n):
            t = S[i][k] / S[k][k]
            for j in range(k, n):
                S[i][j] -= t * S[k][j]
    return True


random.seed(1)
for n in (2, 3, 4, 5, 6):
    for _ in range(25):
        W = [[random.randint(1, 9) ** random.choice((1, 3)) for _ in range(n)] for _ in range(n)]
        M = minors(W[2:], n)
        u = W[0]
        Mu = [sum(M[a][b] * u[b] for b in range(n)) for a in range(n)]
        uu = form(M, u, u)
        # one positive eigenvalue: B(u,u) B(x,x) <= B(u,x)^2 for all x
        check(positive_semidefinite([[Mu[a] * Mu[b] - uu * M[a][b] for b in range(n)] for a in range(n)]), "the form has two positive eigenvalues")

largest = top = 0.0
for trial in range(600):
    n = random.choice((3, 4, 5, 6))
    spread = random.choice((0.5, 2.0, 5.0))
    W = [[math.exp(random.gauss(0, spread)) for _ in range(n)] for _ in range(n)]
    M = minors(W[2:], n)
    u, v = W[0], W[1]
    z = form(M, u, v)
    v = [x / z for x in v]
    p = [u[a] * sum(M[a][b] * v[b] for b in range(n)) for a in range(n)]
    q = [v[b] * sum(M[a][b] * u[a] for a in range(n)) for b in range(n)]
    # agent i has the labels ("x", a), agent j the labels ("y", b); the order is random, every y as early as dominance allows
    xs, ys = random.sample(range(n), n), random.sample(range(n), n)
    order, P, Q = [], 0.0, 0.0
    for a in xs:
        while ys and Q + q[ys[0]] <= P:
            Q += q[ys[0]]
            order.append(("y", ys.pop(0)))
        P += p[a]
        order.append(("x", a))
    order += [("y", b) for b in ys]
    envy, before = 0.0, []
    for kind, a in order:
        if kind == "y":
            before.append(a)
        else:
            envy += sum(u[a] * v[b] * M[a][b] for b in before)
    # the curves H and N of the proof on the common breakpoints
    f, g = [], []
    for kind, a in order:
        if kind == "x":
            f.append((p[a], a))
        else:
            g.append((q[a], a))
    cuts = {0.0, 1.0}
    for part in (f, g):
        s = 0.0
        for t, a in part:
            s += t
            cuts.add(min(1.0, s))
    cuts = sorted(cuts)

    def step(part, t):
        s = 0.0
        for w, a in part:
            s += w
            if t < s:
                return a
        return part[-1][1]

    G, angles = [0.0] * n, []
    integral = first = second = cross = 0.0
    for s, t in zip(cuts, cuts[1:]):
        a, b = step(f, (s + t) / 2), step(g, (s + t) / 2)
        fa = [u[a] / p[a] if c == a else 0.0 for c in range(n)]
        gb = [v[b] / q[b] if c == b else 0.0 for c in range(n)]
        middle = [G[c] + gb[c] * (t - s) / 2 for c in range(n)]
        integral += (t - s) * form(M, fa, middle)
        dH = [fa[c] - u[c] for c in range(n)]
        dN = [gb[c] - v[c] for c in range(n)]
        first -= (t - s) * form(M, dH, dH)
        second -= (t - s) * form(M, dN, dN)
        cross += (t - s) * form(M, dH, [middle[c] - (s + t) / 2 * v[c] for c in range(n)])
        angles.append((form(M, dH, dN) ** 2, form(M, dH, dH) * form(M, dN, dN)))
        G = [G[c] + gb[c] * (t - s) for c in range(n)]
    alpha, beta = form(M, u, u), form(M, v, v)
    check(envy <= integral + 1e-9, "step 1: the envy probability is larger than the integral")
    check(abs(integral - 0.5 - cross) < 1e-6 * (1 + alpha + beta), "step 2: the integral is not 1/2 plus the integral of <H', N>")
    check(abs(first - alpha) < 1e-6 * (1 + alpha) and abs(second - beta) < 1e-6 * (1 + beta), "step 3: the energies are not alpha and beta")
    check(alpha * beta <= 1 + 1e-9, "alpha beta > 1")
    check(all(xy * alpha * beta <= xx_yy * (1 + 1e-6) + 1e-6 for xy, xx_yy in angles), "step 4: the angle between the two spaces")
    check(integral <= 0.5 + 1 / (2 * math.pi) + 1e-9, "step 5: the integral is too large")
    largest, top = max(largest, envy), max(top, integral)
print("Theorem 3: all steps hold in 600 random examples, largest envy probability %.4f, largest integral %.4f, bound %.4f"
      % (largest, top, 0.5 + 1 / (2 * math.pi)))
print("CONFIRMED")

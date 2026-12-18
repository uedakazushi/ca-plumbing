"""Exact finite checks for the two potential formulas and the jet test. Python 3.9+."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import permutations
from math import lcm, prod


def det(rows):
    a = [list(map(F, row)) for row in rows]
    t = F(1)
    for j in range(len(a)):
        k = next((i for i in range(j, len(a)) if a[i][j]), None)
        if k is None:
            return F(0)
        if k != j:
            a[j], a[k] = a[k], a[j]
            t = -t
        t *= a[j][j]
        for i in range(j + 1, len(a)):
            factor = a[i][j] / a[j][j]
            for h in range(j, len(a)):
                a[i][h] -= factor * a[j][h]
    return t


def check_config(t):
    # Edge i in this program is edge i+1 in the paper.
    m = len(t) - 2
    delta = [b - a for a, b in zip(t, t[1:])]
    # Assemble the form by adding the contributions at successive vertices.
    D = [[F(0) for _ in range(m)] for _ in range(m)]
    for a, d in enumerate(delta):
        v = [int(i == a) - int(i == a-1) for i in range(m)]
        for i in range(m):
            for j in range(m):
                D[i][j] += F(v[i] * v[j], d)
    scale = 2 * lcm(*(x.denominator for row in D for x in row))
    assert all((scale * D[i][i]) % 2 == 0 for i in range(m))
    assert all(scale * D[i][i+1] and (scale * D[i][i+1]) % 1 == 0
               for i in range(m-1))
    minors = ratios = 0
    for i in range(m):
        for j in range(i, m):
            sub = [row[i:j+1] for row in D[i:j+1]]
            assert det(sub) == F(t[j+2] - t[i], prod(delta[i:j+2])) != 0
            minors += 1
        if i + 1 < m:
            a, b, c, x = t[i:i+4]
            # Unique fractional linear transformation a,b,c -> 1,0,infinity.
            ratio = F((a-c)*(x-b), (a-b)*(x-c))
            assert ratio == D[i][i]*D[i+1][i+1]/D[i][i+1]**2
            assert ratio not in (0, 1)
            z = ratio * (a-b)
            assert F(z*c - (a-c)*b, z - (a-c)) == x
            ratios += 1
    return minors, ratios


def deriv(poly, letter):
    value = defaultdict(F)
    for word, coeff in poly.items():
        for i, a in enumerate(word):
            if a == letter:
                value[word[i+1:]+word[:i]] += coeff
    return {word: coeff for word, coeff in value.items() if coeff}


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to keep assertions enabled.")
    configs = minors = ratios = 0
    for size in range(3, 7):
        for t in permutations(range(6), size):
            m, r = check_config(t)
            configs += 1
            minors += m
            ratios += r
    print(f"configurations={configs} interval_minors={minors} cross_ratios={ratios}")
    for a in range(-10, 11):
        for b in range(1, 11):
            if a not in (0, b):
                k1, k2, ell = 2*a, 2*b, 2*b
                assert F(k1*k2, ell**2) == F(a, b)
                assert k1*k2 - ell**2 != 0
    # A degree <=3 polynomial on five distinct tangents cannot equal this vector.
    V = [[t**j for j in range(4)] + [int(t == 4)] for t in range(5)]
    assert det(V) == 12
    # Cyclic derivatives of [X1,X2]^2/2 and X1[X2,X3].
    q = {a+b: F(sa*sb, 2) for a, sa in (("12",1),("21",-1))
         for b, sb in (("12",1),("21",-1))}
    assert deriv(q, "1") == {"212": 2, "221": -1, "122": -1}
    assert deriv(q, "2") == {"121": 2, "112": -1, "211": -1}
    triple = {"123": 1, "132": -1}
    for i, j, k in ("123", "231", "312"):
        assert deriv(triple, i) == {j+k: 1, k+j: -1}
    print("A3_framings=190 five_branch_determinant=12 cyclic_derivatives=5 OK")


if __name__ == "__main__":
    main()

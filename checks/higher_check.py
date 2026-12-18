"""Finite checks for Sections 12 and 13. Python 3.9+, standard library.

Compute actual group words modulo J^(d+1) and (X)^3, then compare with
the predicted homogeneous polynomials. Separately compute logarithmic
derivatives of the equivariant linking functions with exact rational jets.
"""
from fractions import Fraction as Q
from math import comb, factorial

ONE = {"": 1}


def add(*polys):
    result = {}
    for p in polys:
        for w, c in p.items():
            result[w] = result.get(w, 0) + c
    return {w: c for w, c in result.items() if c}


def neg(p):
    return {w: -c for w, c in p.items()}


def check_depth(d):
    def mul(p, q):
        result = {}
        for u, a in p.items():
            for v, b in q.items():
                w = u + v
                if len(w) <= d and w.count("X") < 3:
                    result[w] = result.get(w, 0) + a*b
        return {w: c for w, c in result.items() if c}

    def inv(p):
        h = add(ONE, neg(p))
        assert "" not in h
        result = term = ONE
        while term:
            term = mul(h, term)
            result = add(result, term)
        assert mul(p, result) == ONE == mul(result, p)
        return result

    def comm(p, q):
        return mul(mul(p, q), mul(inv(p), inv(q)))

    x = add(ONE, {"X": 1})
    y = add(ONE, {"Y": 1})
    assert comm(x, comm(x, comm(x, y))) == ONE
    k = d - 2
    words = [x]
    for _ in range(k):
        words.append(comm(y, words[-1]))

    def lie(j):
        return {"Y"*(j-i) + "X" + "Y"*i: (-1)**i * comb(j, i)
                for i in range(j+1)}

    first = set()
    for a in range((d-1)//2):
        b = k-a
        group = add(comm(words[a], words[b]), neg(ONE))
        expected = add(mul(lie(a), lie(b)), neg(mul(lie(b), lie(a))))
        assert group == expected and group
        assert all(len(w) == d and w.count("X") == 2 for w in group)
        assert min(group) == "X" + "Y"*a + "X" + "Y"*b
        assert group[min(group)] == (-1)**k
        first.add(min(group))
    assert len(first) == (d-1)//2
    return len(first)


# Lists of coefficients of 1, s^2, s^4, s^6.
def log_unit(f):
    assert f[0] == 1
    result = [Q(0)]
    for k in range(1, len(f)):
        result.append(f[k] - sum(Q(i, k)*result[i]*f[k-i]
                                 for i in range(1, k)))
    return result


def divide(f, g):
    assert g[0] == 1
    result = []
    for k, c in enumerate(f):
        result.append(c - sum(g[i]*result[k-i] for i in range(1, k+1)))
    return result


def log_second(f, pole_term):
    # -s^2/2 times the second derivative of log(s^(2*pole_term) f)
    return [Q(pole_term)] + [-i*(2*i-1)*a
                             for i, a in enumerate(log_unit(f)) if i]


def check_eta(n):
    # eta_n(e^s)/s^2, computed from the Fourier exponents
    f = [Q(2*(1-4*n+n*2**(2*m)), factorial(2*m)) for m in range(1, 5)]
    _, a, b, c = f
    assert a == n + Q(1, 12) and b == Q(n, 6) + Q(1, 360)
    normalized_r = log_second(f, 1)
    p = divide(log_second(normalized_r, -1), normalized_r)
    assert p[:3] == [-1, 0, -3*n*(4*n-1)]
    assert p[3] == 18*a**3 - 90*a*b + 210*c
    return -p[2]/(3*a*a)


if __name__ == "__main__":
    count = sum(check_depth(d) for d in range(5, 13))
    ratios = [check_eta(n) for n in range(1, 101)]
    assert all(a < b for a, b in zip(ratios, ratios[1:]))
    print(f"d=5..12 independent_words={count} eta_jets={len(ratios)} OK")

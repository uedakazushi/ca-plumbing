"""Exact checks for the four-component example in the main paper.

Run with Python 3.9+ and no external packages.  A signed integer i denotes
sigma_i or its inverse.  A polynomial key such as "142" means X_1 X_4 X_2.
All products are in the truncated tensor algebra modulo words of length 4.
"""
from fractions import Fraction
from itertools import product

LETTERS = "1234"
ONE = {"": 1}
X = {i: {i: 1} for i in LETTERS}


def add(*polys):
    result = {}
    for poly in polys:
        for word, value in poly.items():
            result[word] = result.get(word, 0) + value
    return {w: c for w, c in result.items() if c}


def scale(poly, a):
    return {w: c * a for w, c in poly.items() if c * a}


def mul(a, b):
    result = {}
    for u, c in a.items():
        for v, d in b.items():
            if len(u) + len(v) <= 3:
                result[u + v] = result.get(u + v, 0) + c * d
    return {w: c for w, c in result.items() if c}


def bracket(a, b):
    return add(mul(a, b), scale(mul(b, a), -1))


def inv_series(h):
    assert h.get("") == 1
    x = add(ONE, scale(h, -1))
    inverse = add(ONE, x, mul(x, x), mul(mul(x, x), x))
    assert mul(h, inverse) == mul(inverse, h) == ONE
    return inverse


def homogeneous(poly, degree):
    return {w: c for w, c in poly.items() if len(w) == degree}


def inverse(word):
    return [-i for i in reversed(word)]


def commutator(a, b):
    return a + b + inverse(a) + inverse(b)


def twist(i, j):
    path = list(range(j - 1, i, -1))
    return path + [i, i] + inverse(path)


def triple(i, j, k):
    return commutator(twist(i, j), twist(j, k))


def delete_strand(word, omitted):
    """Track original labels, drop crossings involving omitted, freely reduce."""
    labels = list(LETTERS)
    result = []
    for letter in word:
        a, b = abs(letter) - 1, abs(letter)
        if omitted not in (labels[a], labels[b]):
            index = b - int(labels.index(omitted) < a)
            new = index if letter > 0 else -index
            if result and result[-1] == -new:
                result.pop()
            else:
                result.append(new)
        labels[a], labels[b] = labels[b], labels[a]
    assert labels == list(LETTERS)
    return result


def longitudes(word):
    """Compute preferred longitude minus 1 by the Artin action at each crossing.

    At every stage m[j] is the image of the j-th meridian, equal to
    l[j]^-1 (1+X_{labels[j]}) l[j].  The conjugator l[j] follows the
    strand.  For sigma_i the two conjugators become l[b], l[a]*m[b].
    For sigma_i^-1 they become l[b]*m[a]^-1, l[a].
    """
    labels = list(LETTERS)
    meridians = [add(ONE, X[i]) for i in LETTERS]
    m, l = list(meridians), [ONE] * 4
    for letter in word:
        a, b = abs(letter) - 1, abs(letter)
        if letter > 0:
            l[a], l[b] = l[b], mul(l[a], m[b])
            m[a], m[b] = m[b], mul(mul(inv_series(m[b]), m[a]), m[b])
        else:
            l[a], l[b] = mul(l[b], inv_series(m[a])), l[a]
            m[a], m[b] = mul(mul(m[a], m[b]), inv_series(m[a])), m[a]
        labels[a], labels[b] = labels[b], labels[a]
    assert labels == list(LETTERS)
    result = []
    for i, h, original, image in zip(LETTERS, l, meridians, m):
        assert h.get(i, 0) == 0  # no self exponent in the conjugator
        assert mul(mul(inv_series(h), original), h) == image
        result.append(add(h, scale(ONE, -1)))
    return result


def rank(rows, words):
    """Row rank over the rationals, restricted to the given monomials."""
    pivots = {}
    for row in rows:
        v = [Fraction(row.get(w, 0)) for w in words]
        for j in range(len(v)):
            entry = v[j]
            if not entry:
                continue
            if j not in pivots:
                pivots[j] = [e / entry for e in v]
                break
            v = [e - entry * f for e, f in zip(v, pivots[j])]
    return len(pivots)


def dimensions(relations):
    # All relations start in degree two.  Modulo degree four the two-sided
    # ideal is spanned by the relations and their products by one letter.
    assert all(len(w) >= 2 for row in relations for w in row)
    rows = list(relations)
    for row in relations:
        for x in X.values():
            rows.extend((mul(row, x), mul(x, row)))
    two = ["".join(w) for w in product(LETTERS, repeat=2)]
    three = ["".join(w) for w in product(LETTERS, repeat=3)]
    rank2 = rank(rows, two)
    rank23 = rank(rows, two + three)
    # Kernel of projection from the relation space to its quadratic part.
    return rank2, rank23, len(three) - (rank23 - rank2)


def residual(relations):
    """Compute (l4-1)-sum_{i=1}^3 (li-1) in u1,u2,u3,z modulo [ui,uj]."""
    value = add(relations[3], *(scale(r, -1) for r in relations[:3]))
    assert value == homogeneous(value, 3)
    change = {i: {i: 1, "z": -1} for i in "123"}
    change["4"] = {"z": 1}
    terms = []
    for word, coeff in value.items():
        expansion = {"": coeff}
        for letter in word:
            expansion = mul(expansion, change[letter])
        for w, c in expansion.items():
            # Only letters inside the same z-free block commute.
            normal = "z".join("".join(sorted(block)) for block in w.split("z"))
            terms.append({normal: c})
    return add(*terms)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so that assertions are enabled.")
    beta = (inverse(triple(1, 2, 3)) + inverse(triple(1, 2, 4))
            + triple(1, 3, 4) + inverse(triple(2, 3, 4)))
    mirror = [-letter for letter in beta]
    b = commutator(triple(1, 2, 3), twist(3, 4))
    alpha = beta + mirror
    for i in LETTERS:
        assert delete_strand(b, i) == []
        assert delete_strand(alpha, i) == delete_strand(alpha + b, i)

    # Predicted cyclic derivatives; these are compared with the result of
    # applying the crossings, never used as input to the rank calculation.
    x1, x2, x3, x4 = (X[i] for i in LETTERS)
    u1, u2, u3 = (add(X[i], x4) for i in "123")
    q = [bracket(u2, u3), bracket(u3, u1), bracket(u1, u2)]
    q.append(add(*q))
    r = [bracket(x2, bracket(x3, x4)), bracket(bracket(x3, x4), x1),
         bracket(x4, bracket(x1, x2)), bracket(bracket(x1, x2), x3)]
    for word in (beta, mirror):
        data = longitudes(word)
        assert all(not homogeneous(p, 1) for p in data)
        assert [homogeneous(p, 2) for p in data] == q
    assert longitudes(b) == r
    l0, l1 = longitudes(alpha), longitudes(alpha + b)
    assert [add(v, scale(u, -1)) for u, v in zip(l0, l1)] == r
    for data in (l0, l1):
        assert [homogeneous(p, 2) for p in data] == [scale(p, 2) for p in q]
    assert residual(l0) == {}
    assert residual(l1) == {"23z": -2, "2z3": 2, "3z2": 2, "z23": -2,
                            "13z": 2, "1z3": -2, "3z1": -2, "z13": 2}
    assert dimensions(l0) == (3, 26, 41)
    assert dimensions(l1) == (3, 27, 40)
    print("strand deletions=4, quadratic and cubic longitude checks passed")
    for j, rel in enumerate((l0, l1)):
        qrank, total, dim = dimensions(rel)
        print(f"L{j}: rank2={qrank}, rank23={total}, dim(I^3/I^4)={dim}")


if __name__ == "__main__":
    main()

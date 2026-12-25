"""Example 5.1. Recover the generator by threshold enumeration."""
from collections import Counter
from fractions import Fraction as Q
from math import exp, factorial, sqrt

# States are y = 2z. This order is the one used in the paper.
REPS = ((0, 0), (1, 0), (2, -1), (1, -1), (1, 1), (2, 0), (2, -2))


def orbit(y):
    minus = tuple(-i for i in y)
    return max(y, y[::-1], minus, minus[::-1])


def outgoing(y):
    """Off-diagonal entries of 16G, using (3.2) in units of 1/8."""
    row = Counter()
    for i in (0, 1):
        w = 4*y[i] + 2*y[1-i]
        for bit in (0, 1):
            # Integrate over the threshold itself. Only the *other* bit
            # has a Bernoulli weight (1/2). Each unit interval weighs 1/16.
            for u in range(min(0, w-3), max(0, w+3)):
                r, q = int(u < 0), int(u < w)
                t = int(u < w-2*(2*q-1)-(2*bit-1))
                change = 2*r-q-t
                if change:
                    target = list(y)
                    target[i] += change
                    row[tuple(target)] += 1
    return row


def cost(y):
    i, j = y
    return Q((2*i+j)**2+(i+2*j)**2, 16)


def generator():
    classes, todo, seen = {}, [(0, 0)], set()
    while todo:
        state = todo.pop()
        if state in seen:
            continue
        seen.add(state)
        rates = Counter()
        for y, amount in outgoing(state).items():
            todo.append(y)
            rates[orbit(y)] += amount
            rates[orbit(state)] -= amount
        row = [rates[rep] for rep in REPS]
        assert sum(row) == 0
        assert classes.setdefault(orbit(state), row) == row
        assert cost(state) == cost(orbit(state))
    assert len(seen) == 19 and set(classes) == set(REPS)
    return [classes[rep] for rep in REPS], [cost(rep) for rep in REPS]


def enclose(a, f):
    """Rational bounds on the first row of exp(A/2) and its cost."""
    # Here a = 16A. I+A/2 is stochastic and uniformisation uses Poisson(1).
    K = [[Q(v, 32)+(i == j) for j, v in enumerate(row)] for i, row in enumerate(a)]
    assert all(min(row) >= 0 and sum(row) == 1 for row in K)
    law = [Q(1)] + [Q(0)]*6
    partial = [Q(0)]*7
    for n in range(15):
        partial = [s+p/factorial(n) for s, p in zip(partial, law)]
        law = [sum(x*y for x,y in zip(law, col)) for col in zip(*K)]
    denominator = sum(partial)
    remainder = Q(16, 15*factorial(15))
    def bounds(values):
        num = sum(x*y for x,y in zip(partial, values))
        return num/(denominator+remainder), (num+max(values)*remainder)/denominator
    def atom(index, multiplicity):
        return bounds([Q(int(i == index), multiplicity) for i in range(7)])
    return bounds(f), atom(4, 2), atom(1, 4)


def calculate():
    a, f = generator()
    shared, pv, pu = enclose(a, f)
    assert pv[1] < pu[0] and cost((1,1))-cost((-1,1)) == 1
    for lo, hi in (shared, pv, pu):
        assert hi-lo < Q(1,10**12)
    theta = (1-exp(-.5))/2
    # Probabilities of one odd coordinate and two odd coordinates.
    optimum = 2*theta*(1-theta)*5/16 + theta**2/8
    approx, v, u = [float((lo+hi)/2) for lo,hi in (shared,pv,pu)]
    assert 0 < v < approx-optimum
    return a, f, (approx, optimum, approx-optimum, 100*(1-optimum/approx), v, u)


if __name__ == '__main__':
    for item in calculate():
        print(item)

"""Examples in Sections 2, 6 and 8, and the scalar dependence test in Proposition 3.1."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import ceil, exp, isqrt, log, pi, sqrt


def mean_constraint(tex):
    a, tau = Q(1,4), Q(1,32)
    matrix = ((1, 2), (2, 5))
    lam, gamma = [], []
    for i in (0,1):
        plus = minus = 0
        for bit, weight in enumerate((1-a, a)):
            r = matrix[i][1-i]*(bit-a)
            p, m = max(0, matrix[i][i]*(1-a)+r), max(0, matrix[i][i]*a-r)
            assert f'({p},{m})' in tex
            plus += weight*p
            minus += weight*m
        lam.append((plus+minus)/2)
        gamma.append((plus-minus)/4)
    drift = [sum(x*y for x,y in zip(row, gamma)) for row in matrix]
    for v, d in ((lam, 32), (gamma, 64), (drift, 64)):
        assert r'{(%s,%s)}^\top/%d' % (v[0]*d, v[1]*d, d) in tex
    bound = max(sum(map(abs, row)) for row in matrix)
    assert sum(t*t for t in gamma) < 1
    low, high = tau*drift[1] - (bound*tau)**2/2, tau*sum(lam)/2
    assert low > high and all(str(t) in tex for t in (low, high, low-high))
    return low, high, low-high


def dependence(n, k):
    """Exact joint count and discrepancy law. Nh=1/k, with 2N a square."""
    # s=2S_b, z=2D_b. In units of h/4, all three cut points are integers.
    width, radius = 4*n*k, isqrt(2*n)
    assert radius**2 == 2*n
    states = Counter({(0, 0): 1})
    for _ in range(n):
        nxt = Counter()
        for (s, z), mass in states.items():
            x = width//2 + 2*s
            y = x + 2*z
            cuts = sorted({0, x, y-1, y, y+1, width})
            assert cuts[0] == 0 and cuts[-1] == width
            drift = cov = flips = 0
            for lo, hi in zip(cuts, cuts[1:]):
                r, q = int(lo < x), int(lo < y)
                t = int(lo < y+1-2*q)
                dz, w = 2*r-q-t, hi-lo
                nxt[s+1-2*r, z+dz] += mass*w
                assert abs(z+dz) <= 1
                drift += dz*w
                cov += (width*r-x)*dz*w
                flips += (dz % 2)*w
            assert drift == -4*z and flips == 2 and 2*cov >= width
        states = nxt
    d = width**n
    assert sum(states.values()) == d
    ps, pz = Counter(), Counter()
    for (s, z), w in states.items():
        ps[s] += w
        pz[z] += w
        assert states[-s,-z] == w
    h = Q(1,n*k)
    assert Q(pz[-1]+pz[1],d) == (1-(1-h)**n)/2
    tv = Q(sum(abs(d*states[s,z]-ps[s]*pz[z]) for s in ps for z in pz), 2*d*d)
    clip = 4*radius
    witness = Q(-sum(w*z*max(-clip, min(clip,s)) for (s,z),w in states.items()), 2*clip*d)
    bound = 3*n*h/(512*radius)
    assert tv >= witness >= bound
    return [float(x/h)/sqrt(n) for x in (bound,witness,tv)]


def coarse_mesh():
    """The global rounding rule at h=6, with one block and a=1/2."""
    pairs = []
    for threshold in (Q(1,4), Q(3,4)):
        a = Q(1,2)
        first = ceil(a-threshold)
        x = a-6*(first-a)
        mid = a-3*(first-a)
        y = mid-3*(ceil(mid-threshold)-a)
        pairs.append((x,y))
    assert pairs == [(Q(-5,2),Q(7,2)), (Q(7,2),Q(-5,2))]
    return pairs


def fourier():
    t = 2/5
    c = sqrt(-log(t)/(2*pi**2))
    assert abs(exp(-2*pi*pi*c*c)-t) < 1e-15
    ratios = {}
    for i,j in product(range(-1,2), repeat=2):
        n = i*i+j*j
        if n:
            ratios[i,j] = 8*(1-2**(-n))*t**n/(pi*abs(i+sqrt(2)*j))
    largest = max(ratios.values())
    # n=3 cannot occur. The bound sqrt(n)*t**n decreases for n>=4.
    tail = (6/pi)*sqrt(12)*t**4
    assert 1/sqrt(2) < largest == ratios[1,-1] < 1 and tail < 1/5
    return c, largest, tail

"""Exact finite laws and Gaussian smoothing for Section 7.1. Units are h."""
from fractions import Fraction
from functools import lru_cache
import math

THETA = -math.expm1(-1 / 8) / 2
SCALES = (0., .20, .22, .30)


def law(n, fine):
    """Index r counts half units of rounded readings, not physical position."""
    base = 64*n
    weights = [1]
    for b in range(n):
        nxt = [0] * (2*b+3)
        for r, weight in enumerate(weights):
            # x = 1/4 + h*(b/4-r/2). All probabilities have denominator 64N.
            x = 16*n + 2*b - 4*r
            nums = (base-x-1, 4, x-3) if fine else (base-x, 0, x)
            assert sum(nums) == base and min(nums) >= 0
            for step, numerator in enumerate(nums):
                nxt[r+step] += numerator*weight
        weights = nxt
    assert sum(weights) == base**n
    return weights


@lru_cache(None)
def atoms(n):
    """Signed masses of coarse minus fine, in increasing position order."""
    a, b = law(n, False), law(n, True)
    den = (64*n)**n
    signed = [i-j for i, j in zip(a, b)][::-1]
    grid = [Fraction(n, 4) - Fraction(j, 2) for j in range(2*n, -1, -1)]
    assert sum(signed) == 0
    mean = -sum(x*w for x, w in zip(grid, signed)) / den
    raw = Fraction(sum(abs(sum(signed[:i])) for i in range(1, len(grid))), 2*den)
    assert raw == 2*mean == (1-(1-Fraction(1, 8*n))**n)/4
    return tuple(map(float, grid)), tuple(w/den for w in signed), float(mean), float(raw)


def bisect(f, left, right):
    """Bracket a zero of either orientation."""
    positive = f(left) > 0
    assert positive != (f(right) > 0)
    for _ in range(53):
        mid = (left + right)/2
        if (f(mid) > 0) == positive:
            left = mid
        else:
            right = mid
    return (left + right)/2


def finite(n, c, subdivisions=12):
    """Integrate |D| by splitting at sign changes of the smoothed CDF difference."""
    grid, mass, mean, raw = atoms(n)
    if not c:
        return raw
    scale = 1/(c*math.sqrt(2))
    # On the right use the negative survival difference to avoid cancellation.
    def cdf(x):
        sign = 1 if x <= 0 else -1
        return sign * math.fsum(w*math.erfc(sign*(t-x)*scale)
                                for t, w in zip(grid, mass))/2

    # Primitive of D from -infinity to x. For x > 0 use E(X_f-X_c) and
    # the remaining tail. The normal stop-loss function integrates a CDF.
    def integral(x):
        sign = 1 if x <= 0 else -1
        def stop(d):
            return (d*math.erfc(-d*scale)/2 +
                    c*math.exp(-(d*scale)**2)/math.sqrt(2*math.pi))
        return (mean if x > 0 else 0) + math.fsum(
            w*stop(sign*(x-t)) for t, w in zip(grid, mass))

    points = {t + j/(2*subdivisions) for t in grid[:-1] for j in range(subdivisions)}
    points.update(grid)
    # Resolve narrow transitions even at the smallest noise in the plot.
    points.update(t + k*c for t in grid for k in (-6,-3,-1,1,3,6))
    points.update((grid[0]-12*c, grid[-1]+12*c))
    left, last, area = None, 0., 0.
    for x in sorted(points):
        y = cdf(x)
        if not y:
            continue
        if left is not None and (y > 0) != (value > 0):
            at_root = integral(bisect(cdf, left, x))
            area += abs(at_root-last)
            last = at_root
        left, value = x, y
    return area + abs(mean-last)


def harmonics(c):
    """Odd Fourier coefficients of H_c/(theta/2) at positive c."""
    for k in range(1, 100000, 2):
        coefficient = 4*math.exp(-2*(math.pi*c*k)**2)/(math.pi*k)
        if coefficient < 1e-18:
            return
        yield k, coefficient
    raise ValueError('Scale too small for the Fourier cutoff')


def threshold():
    def maximum(c):
        return math.fsum((-1)**(k//2)*a for k, a in harmonics(c)) - .5
    return bisect(maximum, .10, .40)


C_STAR = threshold()


def limit(c):
    """Integrate the negative part on half a period by reflection, (7.1)."""
    if c == 0:
        return THETA/2
    if c >= C_STAR:
        return THETA/4
    series = list(harmonics(c))
    # Maximum at 1/4. The two zeros delimiting reverse flow are
    # 1/2 + x and 1 - x, where H_c(x) = theta/4.
    def level(x):
        return math.fsum(a*math.sin(2*math.pi*k*x) for k, a in series) - .5
    x = bisect(level, 0., .25)
    integral = math.fsum(a*math.cos(2*math.pi*k*x)/(2*math.pi*k) for k, a in series)
    return THETA/4 + 2*THETA*(integral - (.25-x)/2)


def table():
    rows = []
    for n in (1, 4, 16):
        values = [finite(n, c) for c in SCALES]
        for c, value in zip(SCALES, values):
            assert abs(finite(n, c, 64)-value) < 2e-12
        mean = atoms(n)[2]
        assert all(x > y for x, y in zip(values, values[1:]+[mean]))
        rows.append((str(n), mean, *values))
    return rows + [('limit', THETA/4, *(limit(c) for c in SCALES))]


if __name__ == '__main__':
    print('c*', C_STAR)
    for row in table():
        print(*row)

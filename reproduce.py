"""Recompute the examples and Table 1 using only the Python standard library."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

sys.dont_write_bytecode = True
if not __debug__:
    raise SystemExit("Run Python without -O. The numerical checks use assertions.")

from reproduce import checks, exchange, figures, scalar

ROOT = Path(__file__).resolve().parent
PAPER = ROOT/'paper'


def section(name):
    return (PAPER/'manuscript'/'sections'/(name+'.tex')).read_text(encoding='utf-8')


def csv(rows):
    # Only numbers and simple ASCII column names are used.
    return ''.join(','.join(map(str, row))+'\n' for row in rows)


def check_exchange():
    matrix, costs, data = exchange.calculate()
    tex = section('efficiency')
    body = tex.split(r'A=\frac1{16}\begin{pmatrix}')[1].split(r'\end{pmatrix}')[0]
    printed = [[int(s) for s in line.split('&')] for line in body.split('\\\\')]
    assert printed == matrix
    vector = ','.join(str(x*16) for x in costs)
    assert r'f=\frac1{16}{('+vector+r')}^\top' in tex
    shared, optimum, saving, percent, v, u = data
    for value, places in zip(data, (8, 8, 6, 1, 6, 6)):
        assert f'{value:.{places}f}' in tex
    assert f'{percent:.1f}'+r'\%' in tex and tex.count(f'{v:.6f}') == 2
    records = [['2z_1','2z_2']+[f'16A_{i}' for i in range(1,8)]+['16f']]
    records += [(*rep,*row,16*x) for rep,row,x in zip(exchange.REPS,matrix,costs)]
    return csv(records), [
        'Example 5.1 | 19 states, 7 classes, 49 generator entries and 7 costs',
        f'Shared squared cost / h^2 (limit)   {shared:.10f}',
        f'Optimal squared cost / h^2 (limit)  {optimum:.10f}',
        f'Full saving                        {saving:.10f} ({percent:.6f}%)',
        f'Saving from the displayed exchange {v:.10f} (pi_v), pi_u = {u:.10f}',
    ]


def check_table():
    tex = section('circle')
    body = tex.split(r'\midrule')[1].split(r'\bottomrule')[0]
    printed = [line.strip().rstrip('\\').split('&') for line in body.strip().splitlines()]
    assert len(printed) == 4
    table = scalar.table()
    records = [['N','mean','c=0','c=0.20','c=0.22','c=0.30']]
    for (label,*values), actual in zip(table, printed):
        row = [label]+[f'{x:.6f}' for x in values]
        if actual[0] == r'\(\infty\)':
            actual[0] = 'limit'
        assert row == actual, f'Table 1 mismatch. Computed {row}, printed {actual}'
        records.append(row)
    excess = table[2][4]-table[2][1]
    assert table[3][4] == table[3][5] == table[3][1] < table[3][3]
    assert f'{scalar.C_STAR:.6f}' in tex and f'{excess:.5f}' in tex
    assert 3/32 < 1/4 and '3/32<1/4' in tex
    means = [row[1] for row in table]
    grid = sorted([j/200 for j in range(71)]+[scalar.C_STAR])
    rows = [(c,*(scalar.finite(n,c) for n in (1,4,16)),scalar.limit(c)) for c in grid]
    for i in (1,2,3):
        assert all(a[i] > b[i] for a,b in zip(rows,rows[1:]))
        assert rows[-1][i] > means[i-1]
    assert all((row[-1] == means[-1]) == (row[0] >= scalar.C_STAR) for row in rows)
    series = [['c','N1','N4','N16','limit','excess_N16','excess_limit']]
    for r in rows:
        series.append([f'{x:.10f}' for x in (*r,r[3]-means[2],r[4]-means[3])])
    return csv(records),csv(series),figures.curves(rows,means,scalar.C_STAR),[
        'Section 7.1 | all 20 numerical cells agree to six decimal places',
        f'Scalar threshold c*                {scalar.C_STAR:.10f}',
        f'Excess at c = 0.22, N = 16         {excess:.10f}',
        'Excess at c = 0.22, limit          0',
    ]


def other_examples():
    lo, hi, gap = checks.mean_constraint(section('model'))
    assert r'3Nh}{512\sqrt{2N}' in section('chain')
    grids = [['N','1_over_Nh','bound_scaled','witness_scaled','TV_scaled']]
    for k in (2,3,8):
        for n in (2,8,18,32,72):
            grids.append([n,k]+[f'{x:.10f}' for x in checks.dependence(n,k)])
    for a,b in checks.coarse_mesh():
        assert f'({a},{b})' in section('heat')
    c, peak, tail = checks.fourier()
    assert r'24(1+\sqrt2)/(25\pi)' in section('direction')
    return csv(grids),[
        f'Example 2.1 | mean constraint gap at least {lo} - {hi} = {gap}',
        'Proposition 3.1 | exact joint counts and lower bounds on 15 meshes',
        'Section 6.2 | h = 6 gives identical endpoint laws',
        f'Section 8.2 | c = {c:.8f}, peak ratio {peak:.8f}, tail bound {tail:.8f}',
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true',help='Replace the reference files in results/')
    args = ap.parse_args()
    generator, first = check_exchange()
    table, curves, plot, second = check_table()
    dependence, third = other_examples()
    report = '\n'.join(first+['']+second+['']+third)+'\n'
    files = {'generator.csv': generator,'table-1.csv': table,'curves.csv': curves,
             'exchange.svg': figures.exchange(),'plateau.svg': plot,
             'dependence.csv': dependence,'numbers.txt': report}
    if not args.write:
        for line in (PAPER/'SHA256SUMS').read_text().splitlines():
            digest, name = line.split('  ',1)
            assert sha256((PAPER/name).read_bytes()).hexdigest() == digest, name
    for name, content in files.items():
        dest = ROOT/'results'/name
        if args.write:
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(content.encode('utf-8'))
        else:
            assert dest.read_bytes() == content.encode('utf-8'), f'Changed result: {name}'
    print(report)
    print(table)
    print('Wrote results.' if args.write else 'PASS | paper checksums and all seven result files match.')


if __name__ == '__main__':
    main()

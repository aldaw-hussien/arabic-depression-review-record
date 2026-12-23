# Usage: python3 sample_d1_analysis.py RETURNED_BLINDED.xlsx sample_d1_key.xlsx
# "Relevant" = include; "Not relevant" = exclude; "Unsure" is reported separately and counted as include in the strict reading.
import sys, openpyxl, math
ret = openpyxl.load_workbook(sys.argv[1], data_only=True)['Titles']
key = openpyxl.load_workbook(sys.argv[2], data_only=True)['Key']
dec = {int(r[0]): (str(r[2]).strip() if r[2] else '') for r in ret.iter_rows(min_row=2, values_only=True) if r[0]}
K = [(int(r[0]), r[1], r[2], r[3]) for r in key.iter_rows(min_row=2, values_only=True) if r[0]]
miss = [x for x in K if x[0] not in dec or dec[x[0]] == '']
if miss: print('WARNING: blank decisions for No.', [x[0] for x in miss])
def tab(strict):
    t = {}
    for n, i, g, ti in K:
        d = dec.get(n, '')
        if not d: continue
        r = 'Inc' if (d == 'Relevant' or (strict and d == 'Unsure')) else 'Exc'
        f = 'Exc' if g.startswith('first-pass') else 'Inc'
        t[(f, r)] = t.get((f, r), 0) + 1
    return t
for strict in (False, True):
    t = tab(strict); a, b, c, d = t.get(('Inc','Inc'),0), t.get(('Inc','Exc'),0), t.get(('Exc','Inc'),0), t.get(('Exc','Exc'),0)
    n = a+b+c+d; po = (a+d)/n; pe = ((a+b)*(a+c)+(c+d)*(b+d))/n**2
    k = (po-pe)/(1-pe) if pe < 1 else float('nan')
    print(f"\n{'Unsure counted as Relevant' if strict else 'Unsure excluded as Not relevant'}")
    print(f"  authors x reviewer: Inc-Inc {a}; Inc-Exc {b}; Exc-Inc {c}; Exc-Exc {d}; n={n}")
    print(f"  observed agreement {a+d}/{n} = {po:.3f}; Cohen's kappa = {k:.3f}")
    ne = c + d
    print(f"  first-pass exclusions flagged Relevant by reviewer: {c} of {ne}" + (f" (upper 95% bound for the miss rate, rule of three: {3/ne:.3f})" if c == 0 else ''))
print('\nExclusions flagged Relevant/Unsure:')
for n, i, g, ti in K:
    if g.startswith('first-pass') and dec.get(n) in ('Relevant', 'Unsure'): print(f"  No.{n} {i} [{dec[n]}] {ti}")
print('Controls missed (core studies marked Not relevant):')
for n, i, g, ti in K:
    if g.startswith('core') and dec.get(n) == 'Not relevant': print(f"  No.{n} {i} {ti}")

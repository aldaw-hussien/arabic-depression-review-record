"""Recomputes the counts of the selection flow (Figure 2 and Table B2 of the paper).
Inputs (same folder): MASTER_REGISTER_UNIFIED.csv (one row per unique record) and SEARCH_ROW_COUNTS.csv (rows returned by each source).
Run: python3 -I recompute_final_counts.py .   -> prints the counts and ends with ALL CHECKS PASS."""
import csv, sys, os, collections as C
d = sys.argv[1] if len(sys.argv) > 1 else '.'
reg = list(csv.DictReader(open(os.path.join(d, 'MASTER_REGISTER_UNIFIED.csv'), encoding='utf-8-sig')))
src = list(csv.DictReader(open(os.path.join(d, 'SEARCH_ROW_COUNTS.csv'), encoding='utf-8-sig')))
ok = True
def chk(name, got, exp):
    global ok
    good = got == exp; ok &= good
    print(f"{name:62s} {got!s:>7}  expected {exp!s:>7}  {'OK' if good else 'CHECK'}")
role = C.Counter(r['role'] for r in reg); disp = C.Counter(r['disposition'] for r in reg)
db = sum(int(s['rows_returned']) for s in src if s['group'] == 'database')
oth = sum(int(s['rows_returned']) for s in src if s['group'] == 'other method')
unidentified = 1
unique = len(reg)
identified = db + oth
dup = identified - unidentified - unique
chk('Rows from databases', db, 2555); chk('Rows from other methods', oth, 313)
chk('Records identified', identified, 2868); chk('Unique records', unique, 2387)
chk('Duplicates removed (identified - unidentifiable - unique)', dup, 480)
first = disp['excluded at first-pass screening (title and abstract)']; man = disp['excluded at title and abstract']
chk('Excluded at first-pass screening', first, 1373); chk('Excluded after manual screening', man, 924)
notret = disp['excluded: full text not retrieved']
related = sum(v for k, v in disp.items() if k.startswith('excluded: related report'))
ft = disp['excluded after full-text assessment']; case = sum(v for k, v in disp.items() if k.startswith('excluded: assessed case'))
inc = role['S'] + role['SP']
assessed = ft + case + inc
chk('Reports sought', notret + related + assessed, 90); chk('  not retrieved', notret, 2); chk('  related reports', related, 3)
chk('  assessed in full text', assessed, 85); chk('Excluded at full text', ft, 42); chk('Separate assessed case', case, 0)
chk('Included documents', inc, 43); chk('  core studies (S)', role['S'], 35); chk('  supporting documents (SP)', role['SP'], 8)
chk('Excluded records (EX)', role['EX'], 2344); chk('Unique = S + SP + EX', unique, role['S'] + role['SP'] + role['EX'])
chk('Reports of included documents (documents + 2 related reports)', inc + 2, 45)
ids = [r['id'] for r in reg]; chk('Identifiers unique', len(set(ids)), 2387)
chk('Every record has at least one source', sum(1 for r in reg if not (r['identified_in_databases'] or r['identified_by_other_methods'])), 0)
nodb = sum(1 for r in reg if r['role'] != 'EX' and not r['identified_in_databases'])
chk('Included documents in no database export', nodb, 13)
for s in src:
    n = sum(1 for r in reg if s['source'] in (r['identified_in_databases'] + '; ' + r['identified_by_other_methods']).replace('expert suggestion', 'expert suggestion').split('; '))
    if s['source'] == 'Elicit':
        chk('Records carrying the Elicit flag = distinct cited papers counted', n, int(s['rows_returned']))
        continue
    chk(f"Unique records of {s['source']} <= rows returned", n <= int(s['rows_returned']), True)
print('ALL CHECKS PASS' if ok else 'SOME CHECKS FAILED'); sys.exit(0 if ok else 1)

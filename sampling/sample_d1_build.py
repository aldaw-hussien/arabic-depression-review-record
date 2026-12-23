# Builds the blinded third-reviewer sample (read-only on the register).
# Frame A: 1,373 first-pass exclusions (title level). Frame B: 35 core studies (control).
import csv, random, json, hashlib, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
REG = sys.argv[1]; OUT = sys.argv[2]
SEED, NA, NB = 20261204, 200, 20
rows = list(csv.DictReader(open(REG, encoding='utf-8-sig')))
A = [r for r in rows if r['disposition'] == 'excluded at first-pass screening (title and abstract)']
B = [r for r in rows if r['disposition'] == 'core study']
assert len(A) == 1373 and len(B) == 35
rnd = random.Random(SEED)
sa = rnd.sample(A, NA); sb = rnd.sample(B, NB)
items = [(r, 'first-pass exclusion') for r in sa] + [(r, 'core study (control)') for r in sb]
rnd.shuffle(items)
# blinded sheet
wb = Workbook(); ws = wb.active; ws.title = 'Titles'
hdr = ['No.', 'Title', 'Decision (choose from list)']
ws.append(hdr)
for i, (r, g) in enumerate(items, 1): ws.append([i, r['title'].strip(), None])
thin = Side(style='thin', color='BBBBBB'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
for c in ws[1]:
    c.font = Font(name='Arial', bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F3864')
    c.alignment = Alignment(horizontal='center', vertical='center')
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.font = Font(name='Arial', size=11); c.border = bd
        c.alignment = Alignment(wrap_text=True, vertical='top')
    row[2].fill = PatternFill('solid', fgColor='FFF2CC')
ws.column_dimensions['A'].width = 7; ws.column_dimensions['B'].width = 95; ws.column_dimensions['C'].width = 26
ws.freeze_panes = 'A2'
dv = DataValidation(type='list', formula1='"Relevant,Not relevant,Unsure"', allow_blank=True)
dv.error = 'Choose Relevant, Not relevant or Unsure'; ws.add_data_validation(dv); dv.add(f'C2:C{len(items)+1}')
ins = wb.create_sheet('Instructions', 0)
text = [
 'Instructions for the reviewer',
 '',
 'The sheet "Titles" lists 220 titles of papers found while searching for research on detecting depression in Arabic social-media text.',
 'For each title, choose one value in the yellow column:',
 '   Relevant      = the paper should be read in full for a review on depression detection from Arabic social-media text (posts, tweets, forums).',
 '   Not relevant  = it should not.',
 '   Unsure        = the title alone does not let you decide.',
 'Judge from the title only. Please do not search for the papers or look anything up.',
 'Most titles are expected to be "Not relevant"; this is normal.',
 'Please work alone and return the same file. Estimated time: 30 to 40 minutes.',
]
for t in text: ins.append([t])
ins['A1'].font = Font(name='Arial', bold=True, size=14)
for r in range(2, len(text)+1): ins.cell(r, 1).font = Font(name='Arial', size=11)
ins.column_dimensions['A'].width = 130
wb.save(f'{OUT}/sample_d1_third_reviewer_blinded.xlsx')
# key (kept by the authors)
wk = Workbook(); k = wk.active; k.title = 'Key'
k.append(['No.', 'Register ID', 'Group', 'Title', 'Year'])
for i, (r, g) in enumerate(items, 1): k.append([i, r['id'], g, r['title'].strip(), r['year']])
for c in k[1]: c.font = Font(name='Arial', bold=True)
k.column_dimensions['D'].width = 90; k.freeze_panes = 'A2'
wk.save(f'{OUT}/sample_d1_key.xlsx')
meta = dict(seed=SEED, frame_first_pass_exclusions=len(A), frame_core=len(B), sampled_exclusions=NA, sampled_controls=NB,
            total=len(items), register_sha256=hashlib.sha256(open(REG,'rb').read()).hexdigest(),
            method='random.Random(seed).sample for each frame, then random.Random(seed).shuffle of the combined list (same generator, sequential)')
json.dump(meta, open(f'{OUT}/sample_d1_sampling_metadata.json', 'w'), indent=1)
print(meta)

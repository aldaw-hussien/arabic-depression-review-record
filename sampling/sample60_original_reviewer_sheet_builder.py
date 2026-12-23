import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
S=pd.read_pickle('sample.pkl')
F=lambda **k:Font(**{'name':'Arial','size':10,**k})
H=PatternFill('solid',fgColor='1F3864');thin=Side(style='thin',color='BBBBBB');B=Border(left=thin,right=thin,top=thin,bottom=thin)
def head(ws,row,vals):
    for c,v in enumerate(vals,1):
        x=ws.cell(row,c,v);x.font=Font(name='Arial',size=10,bold=True,color='FFFFFF');x.fill=H;x.alignment=Alignment(wrap_text=True,vertical='center')
# ---------- reviewer file
wb=Workbook();ws=wb.active;ws.title='Instructions'
txt=[('Independent screening of a random sample (60 records)',True),
('Topic: depression detection from Arabic social-media text.',False),
('Your task: for each record on the sheet "Records", read the title and abstract only and choose Include or Exclude in column F.',False),
('',False),
('INCLUDE only if ALL THREE hold (judged from the title and abstract):',True),
('1. DEPRESSION is a target of the study (a depression label, class, score or symptom set). Not enough: general "mental health", emotion or sentiment only.',False),
('2. ARABIC text is the data (Arabic or dialect tweets, posts, forum text, or a translated-to-Arabic dataset).',False),
('3. The data are written TEXT from social media or online sources, and the study builds, evaluates or analyses an automated method or dataset for it.',False),
('',False),
('EXCLUDE if any of the following:',True),
('- the target is suicide only, anxiety/PTSD/OCD only, emotion only, sentiment only, cyberbullying or hate speech;',False),
('- the data are speech/audio, video or images;',False),
('- the study is clinical, a questionnaire/psychometric study, or a survey of people (not text data);',False),
('- the data are not Arabic (for example English only);',False),
('- the abstract does not clearly show all three conditions: when in doubt, choose Exclude.',False),
('',False),
('Rules of the exercise:',True),
('Work alone, do not search the web for the records and do not ask anyone. Use only what is written on the sheet.',False),
('Do not try to guess what the first reviewer decided. Some records are Include and some are Exclude; the proportion is not stated.',False),
('Column G is optional: write a short reason when you are unsure. Expected time: 30 to 45 minutes.',False)]
for i,(t,b) in enumerate(txt,1):
    c=ws.cell(i,1,t);c.font=F(bold=b,size=12 if i==1 else 10);c.alignment=Alignment(wrap_text=True,vertical='top')
ws.column_dimensions['A'].width=120
r=wb.create_sheet('Records')
head(r,1,['Sample ID','Year','Title','Abstract','Authors','Decision (Include / Exclude)','Optional note'])
r.row_dimensions[1].height=30
for i,row in S.iterrows():
    vals=[row['Sample ID'],row.Year,row.Title,row.ab_,row.Authors if isinstance(row.Authors,str) else '']
    for c,v in enumerate(vals,1):
        x=r.cell(i+2,c,v);x.font=F();x.alignment=Alignment(wrap_text=True,vertical='top');x.border=B
    r.cell(i+2,6).fill=PatternFill('solid',fgColor='FFF2CC');r.cell(i+2,6).border=B;r.cell(i+2,7).border=B
    r.cell(i+2,6).font=F(bold=True,color='0000FF')
for col,w in zip('ABCDEFG',[10,7,45,95,25,18,30]): r.column_dimensions[col].width=w
dv=DataValidation(type='list',formula1='"Include,Exclude"',allow_blank=True);r.add_data_validation(dv);dv.add(f'F2:F{len(S)+1}')
r.freeze_panes='D2'
wb.save('Reviewer_Sample_for_Second_Reviewer.xlsx')
# ---------- key file (private)
k=Workbook();s=k.active;s.title='Agreement'
n=len(S)
head(s,1,['Sample ID','Title','First reviewer (me)','Second reviewer (paste here)','Agree?','Source stratum'])
for i,row in S.iterrows():
    r_=i+2
    mine='Include' if row.mine.startswith('Include') else 'Exclude'
    vals=[row['Sample ID'],row.Title,mine,None,f'=IF(D{r_}="","",IF(C{r_}=D{r_},1,0))','Sought for full text (stratum of 80)' if mine=='Include' else 'Manually excluded (stratum of 770)']
    for c,v in enumerate(vals,1):
        x=s.cell(r_,c,v);x.font=F();x.alignment=Alignment(wrap_text=True,vertical='top')
    s.cell(r_,4).font=F(color='0000FF')
last=n+1
s['H1']='Result';s['H1'].font=F(bold=True)
rows=[('Records rated',f'=COUNTA(D2:D{last})'),
('Agreements',f'=SUM(E2:E{last})'),
('Observed agreement',f'=IF(I2=0,"",I3/I2)'),
('Both Include',f'=COUNTIFS(C2:C{last},"Include",D2:D{last},"Include")'),
('Mine Include, theirs Exclude',f'=COUNTIFS(C2:C{last},"Include",D2:D{last},"Exclude")'),
('Mine Exclude, theirs Include',f'=COUNTIFS(C2:C{last},"Exclude",D2:D{last},"Include")'),
('Both Exclude',f'=COUNTIFS(C2:C{last},"Exclude",D2:D{last},"Exclude")'),
('Expected agreement by chance','=IF(I2=0,"",((I5+I6)*(I5+I7)+(I7+I8)*(I6+I8))/(I2*I2))'),
("Cohen's kappa",'=IF(I2=0,"",(I4-I9)/(1-I9))')]
for i,(a,b) in enumerate(rows):
    s.cell(2+i-0,8,a).font=F();c=s.cell(2+i,9,b);c.font=F()
s['I4'].number_format='0.0%';s['I9'].number_format='0.000';s['I10'].number_format='0.000'
s['H12']='The sample is stratified: 40 manually excluded records and 20 records sent to full text. Kappa describes agreement within this design; report it with the stratification.';s['H12'].font=F(italic=True,size=9)
s['H12'].alignment=Alignment(wrap_text=True,vertical='top');s.merge_cells('H12:J15')
for col,w in zip('ABCDEFHI',[10,60,16,22,9,34,32,10]): s.column_dimensions[col].width=w
k.save('PRIVATE_Key_and_Agreement.xlsx')

# Re-executes the sampling logic of sample60_original_sampling_script.py with the same pandas calls and seeds.
# Usage: python3 -I sample60_reproduce.py MASTER.xlsx OUTDIR INPUT_FOLDER
import sys,re,csv,json,random,pandas as pd,numpy as np
csv.field_size_limit(10**9)
MASTER,OUT=sys.argv[1],sys.argv[2]; O=sys.argv[3].rstrip('/')+'/'
RRCSV=O+'Sentiment_NLP.csv'
M=pd.read_excel(MASTER,sheet_name='All records')
u=pd.read_excel(O+'Scopus_Merged_A_B.xlsx',sheet_name='Scopus 2121')
oa=pd.read_excel(O+'OpenAlex_Results.xlsx',sheet_name='OpenAlex 71')
r69=pd.read_excel(O+'Rule_Elicit_RR.xlsx',sheet_name='69 not examined')
n=lambda s:re.sub(r'[^a-z0-9]','',str(s).lower())
rr={n(r['Title']):r for r in csv.DictReader(open(RRCSV,encoding='utf8'))}
ux={}
for _,r in r69.iterrows():
    x=rr.get(n(r['Title']))
    if x: ux[r['Title']]=dict(title=r['Title'],doi=r['DOI'] if isinstance(r['DOI'],str) else x.get('DOI'),abs=x['Abstract'])
ab={};abd={}
def add(t,d,a):
    if isinstance(a,str) and len(a)>80:
        ab.setdefault(n(t),a)
        if isinstance(d,str) and d.strip(): abd.setdefault(d.lower().strip(),a)
for _,r in u.iterrows(): add(r['Title'],r['DOI'],r['Abstract'])
for _,r in oa.iterrows(): add(r['Title'],r['DOI'],r['Abstract'])
for v in ux.values(): add(v['title'],v.get('doi'),v.get('abs'))
def get(r):
    d=str(r.DOI).lower().strip()
    return abd.get(d) or ab.get(n(r.Title))
M['ab_']=M.apply(get,axis=1)
man=M[M.Status=='Excluded at title/abstract (manual)']
sought=M[M.Status.isin(['Included','Excluded at full text','Pending full text'])]
print('frames A,A_ab,B,B_ab =',len(man),man.ab_.notna().sum(),len(sought),sought.ab_.notna().sum())
random.seed(20261006)
A=man[man.ab_.notna()].sample(40,random_state=20261006)
B=sought[sought.ab_.notna()].sample(20,random_state=20261006)
S_=pd.concat([A,B]).sample(frac=1,random_state=7).reset_index(drop=True)
S_['Sample ID']=['R%02d'%(i+1) for i in range(len(S_))]
S_['mine']=S_.Status.map(lambda s:'Exclude' if s.startswith('Excluded at title') else 'Include (sent to full text)')
# comparison with approved lists (read-only)
R=pd.read_excel(O+'Reviewer_Sample_for_Second_Reviewer.xlsx',sheet_name='Records')
K=pd.read_excel(O+'PRIVATE_Key_and_Agreement.xlsx',sheet_name='Agreement')
res=dict(master=MASTER.split('/')[-1],pandas=pd.__version__,numpy=np.__version__,
 frame_A=int(len(man)),frame_A_with_abstract=int(man.ab_.notna().sum()),frame_B=int(len(sought)),frame_B_with_abstract=int(sought.ab_.notna().sum()),
 ids_equal=list(S_['Sample ID'])==list(R['Sample ID']),
 titles_same_order=int(sum(n(a)==n(b) for a,b in zip(S_.Title,R.Title))),
 abstracts_identical=int(sum(str(a)==str(b) for a,b in zip(S_.ab_,R.Abstract))),
 abstracts_identical_first700=int(sum(str(a)[:700]==str(b)[:700] for a,b in zip(S_.ab_,R.Abstract))),
 key_identical=int(sum((m=='Include')==x.startswith('Include') for m,x in zip(K['First reviewer (me)'],S_.mine))),
 key_titles_identical=int(sum(n(a)==n(b) for a,b in zip(S_.Title,K['Title']))),
 strata=S_.mine.value_counts().to_dict())
json.dump(res,open(OUT+'/sample60_repro_'+MASTER.split('/')[-1]+'.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
S_[['Sample ID','No.','Title','Status']].to_csv(OUT+'/sample60_ids_reproduced_'+MASTER.split('/')[-1]+'.csv',index=False)

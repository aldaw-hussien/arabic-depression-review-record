import pickle,pandas as pd,re,random
M=pd.read_excel('INPUT_DIR/Master_Records_PRISMA.xlsx',sheet_name='All records')
S='INPUT_DIR/'
u=pickle.load(open(S+'u3.pkl','rb'));oa=pickle.load(open(S+'oa.pkl','rb'));ux=pickle.load(open(S+'unexam.pkl','rb'))
n=lambda s:re.sub(r'[^a-z0-9]','',str(s).lower())
ab={};abd={}
def add(t,d,a):
    if isinstance(a,str) and len(a)>80:
        ab.setdefault(n(t),a)
        if isinstance(d,str) and d.strip(): abd.setdefault(d.lower().strip(),a)
for _,r in u.iterrows(): add(r.Title,r.DOI,r.Abstract)
for _,r in oa.iterrows(): add(r.title,r.doi,r.abstract)
for v in ux.values(): add(v['title'],v.get('doi'),v.get('abs'))
def get(r):
    d=str(r.DOI).lower().strip()
    return abd.get(d) or ab.get(n(r.Title))
M['ab_']=M.apply(get,axis=1)
man=M[M.Status=='Excluded at title/abstract (manual)']
sought=M[M.Status.isin(['Included','Excluded at full text','Pending full text'])]
print(len(man),man.ab_.notna().sum(),len(sought),sought.ab_.notna().sum())
random.seed(20261006)
A=man[man.ab_.notna()].sample(40,random_state=20261006)
B=sought[sought.ab_.notna()].sample(20,random_state=20261006)
S_=pd.concat([A,B]).sample(frac=1,random_state=7).reset_index(drop=True)
S_['Sample ID']=['R%02d'%(i+1) for i in range(len(S_))]
S_['mine']=S_.Status.map(lambda s:'Exclude' if s.startswith('Excluded at title') else 'Include (sent to full text)')
S_.to_pickle('sample.pkl')
print(S_.mine.value_counts())

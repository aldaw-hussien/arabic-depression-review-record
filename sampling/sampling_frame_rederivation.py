# READ-ONLY re-derivation of the sampling-frame figures (763/770, 49/80, 139, 680, 29). Nothing is written except stdout.
# Logic of sample60_original_sampling_script.py (first sample) and sample89_original_sampling_script.py (second sample). PRIVATE_Key files are NOT opened.
import openpyxl,re,unicodedata,csv,collections
import sys; O=sys.argv[1].rstrip('/')+'/'  # folder holding the input files
csv.field_size_limit(10**9)
def norm(t):
    t=unicodedata.normalize("NFKC",str(t or "")).lower(); return re.sub(r"[^a-z0-9؀-ۿ]+","",t)
def ndoi(d):
    d=str(d or "").lower().strip(); d=re.sub(r"^https?://(dx\.)?doi\.org/","",d); return d if d.startswith("10.") else ""
def okab1(a): return bool(a) and len(str(a).strip())>80 and str(a).strip().lower() not in('none','[no abstract available]','nan')
def sheet(path,pred):
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True); n=[s for s in wb.sheetnames if pred(s)][0]
    it=wb[n].iter_rows(values_only=True); h=[str(c) if c is not None else '' for c in next(it)]
    return h,[dict(zip(h,r)) for r in it]
# ---------- first exercise Master_Records_PRISMA.xlsx ----------
_,M=sheet(O+'Master_Records_PRISMA.xlsx',lambda s:s=='All records')
A=[norm(r['Title']) for r in M if str(r['Status']).startswith('Excluded at title/abstract (manual)')]
B=[norm(r['Title']) for r in M if str(r['Status']) in('Excluded at full text','Included','Pending full text')]
so=set()
for f,pre in(('Scopus_Merged_A_B.xlsx','Scopus'),('OpenAlex_Results.xlsx','OpenAlex')):
    for r in sheet(O+f,lambda s,p=pre:s.startswith(p))[1]:
        if okab1(r.get('Abstract')): so.add(norm(r['Title']))
_,R69=sheet(O+'Rule_Elicit_RR.xlsx',lambda s:s.startswith('69'))
r69={norm(r['Title']) for r in R69}
rrab={norm(r['Title']) for r in csv.DictReader(open(O+'Sentiment_NLP.csv',encoding='utf8')) if okab1(r['Abstract'])}
has=lambda t:t in so or (t in rrab and t in r69)
FA=[t for t in A if has(t)]; FB=[t for t in B if has(t)]
print('FIRST EXERCISE (Master_Records_PRISMA.xlsx): stratum A',len(A),'with readable abstract',len(FA),'| stratum B',len(B),'with readable abstract',len(FB))
print('  Stratum B records with an abstract only in the RR export / total in B:',len(B)-len(FB),'without')
# ---------- second exercise (17 Oct state), Master r5 + Scopus/OpenAlex only ----------
ab=set()
for f,pre in(('Scopus_Merged_A_B.xlsx','Scopus'),('OpenAlex_Results.xlsx','OpenAlex')):
    h,rows=sheet(O+f,lambda s,p=pre:s.startswith(p))
    for r in rows:
        a=r.get('Abstract')
        if a and len(str(a))>80 and str(a).strip().lower() not in("none","[no abstract available]"):
            d=ndoi(r.get('DOI')); 
            if d: ab.add('d:'+d)
            if r.get('Title'): ab.add('t:'+norm(r['Title']))
_,S1=sheet(O+'Reviewer_Sample_for_Second_Reviewer.xlsx',lambda s:s=='Records')
prev={norm(r['Title']) for r in S1 if r.get('Title')}
print('first-sample titles read from Reviewer_Sample_for_Second_Reviewer.xlsx (not the private key):',len(prev))
_,M5=sheet(O+'Master_Records_PRISMA_current.xlsx',lambda s:s=='All records')
a_,b_,drop=0,0,collections.Counter()
for r in M5:
    st=str(r['Status'])
    if st.startswith('Excluded at title/abstract (manual)'): g='A'
    elif st in('Included','Excluded at full text','Pending full text') or r['Stage'] in('Sought','Assessed'): g='B'
    else: drop['other']+=1; continue
    t=r['Title']; d=ndoi(r.get('DOI'))
    has2=(('d:'+d) in ab if d else False) or (('t:'+norm(t)) in ab)
    if norm(t) in prev: drop['prev_sampled']+=1; continue
    if not has2: drop['no_abstract']+=1; continue
    if g=='A': a_+=1
    else: b_+=1
print('SECOND EXERCISE (Master r5, 17 Oct): frame A',a_,'frame B',b_,'dropped',dict(drop))
# ---------- cross-checks of the companion figures quoted in scope.tex ----------
rr_only_A=[t for t in A if (t not in so) and (t in rrab and t in r69)]
sampA=[t for t in prev]
print('RR-only supplied records in stratum A frame (text: 51):',len(rr_only_A),'| of these in the first sample (text: 8):',len([t for t in rr_only_A if t in prev]),'| not in first sample (text: 43):',len([t for t in rr_only_A if t not in prev]))
inA=[t for t in FA if t in prev]; print('first-sample titles inside the 763 frame (text: 40):',len(inA),'| 763-40 =',len(FA)-len(inA))
Bnoread=[t for t in B if (t not in so) and (t in rrab) and not (t in r69)]
print('Stratum B records with an RR-export abstract that the 60-script did not read (text: "Eleven of the 80"):',len(Bnoread))
Bfp=[t for t in B if t in prev]; print('first-sample titles in stratum B (text: 20):',len(Bfp))
no1=[r for r in M if str(r['No.'])=='1'][0]; t1=norm(no1['Title']); print('No.1 status in Master_Records_PRISMA.xlsx:',no1['Status'],'| has readable abstract (script rule):',has(t1))
tot_all=[r for r in M if str(r['Status']).startswith('Excluded at title/abstract (manual)')]
print('Master_Records_PRISMA.xlsx manual title/abstract exclusions now:',len(tot_all))

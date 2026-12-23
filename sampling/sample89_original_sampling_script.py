# Read-only on all inputs. Builds a blinded stratified sample for a second (independent) title/abstract screener.
import openpyxl, re, random, unicodedata, hashlib, json, csv, sys
OUT="OUTPUT_DIR"
MASTER="INPUT_DIR/Master_Records_PRISMA.xlsx"
SCOPUS="INPUT_DIR/Scopus_Merged_A_B.xlsx"; OPENALEX="INPUT_DIR/OpenAlex_Results.xlsx"
PREV="INPUT_DIR/PRIVATE_Key_and_Agreement_COMPLETED.xlsx"
SEED=20261017; N_A=60; N_B=30
def norm(t): 
    t=unicodedata.normalize("NFKC",str(t or "")).lower(); return re.sub(r"[^a-z0-9؀-ۿ]+","",t)
def ndoi(d):
    d=str(d or "").lower().strip(); d=re.sub(r"^https?://(dx\.)?doi\.org/","",d); return d if d.startswith("10.") else ""
# abstracts
ab={}  # key -> abstract
def load(path,sheet):
    wbk=openpyxl.load_workbook(path,read_only=True,data_only=True); ws=wbk[[n for n in wbk.sheetnames if n.startswith(sheet)][0]]; rows=ws.iter_rows(values_only=True); h=[str(c) for c in next(rows)]
    ti,ai,di=h.index("Title"),h.index("Abstract"),h.index("DOI")
    for r in rows:
        a=r[ai]
        if a and len(str(a))>80 and str(a).strip().lower() not in ("none","[no abstract available]"):
            if r[di] and ndoi(r[di]): ab.setdefault("d:"+ndoi(r[di]),str(a))
            if r[ti]: ab.setdefault("t:"+norm(r[ti]),str(a))
load(SCOPUS,"Scopus"); load(OPENALEX,"OpenAlex")
# previously sampled (exclude)
ws=openpyxl.load_workbook(PREV,read_only=True,data_only=True)["Agreement"]
prev={norm(r[1]) for r in list(ws.iter_rows(values_only=True))[1:] if r[1]}
# master
ws=openpyxl.load_workbook(MASTER,read_only=True,data_only=True)["All records"]; rows=list(ws.iter_rows(values_only=True)); h=[str(c) for c in rows[0]]; ix={n:i for i,n in enumerate(h)}
A,B,drop=[],[],{"no_abstract":0,"prev_sampled":0,"other":0}
for r in rows[1:]:
    st=str(r[ix["Status"]]); no=r[ix["No."]]
    if st.startswith("Excluded at title/abstract (manual)"): grp="A"
    elif st in ("Included","Excluded at full text","Pending full text") or r[ix["Stage"]] in ("Sought","Assessed"): grp="B"
    else: drop["other"]+=1; continue
    t=r[ix["Title"]]; d=ndoi(r[ix["DOI"]]); a=ab.get("d:"+d) if d else None
    a=a or ab.get("t:"+norm(t))
    if norm(t) in prev: drop["prev_sampled"]+=1; continue
    if not a: drop["no_abstract"]+=1; continue
    rec=dict(master_no=no,year=r[ix["Year"]],title=str(t),authors=str(r[ix["Authors"]]),abstract=a,group=grp,status=st,em_id=str(r[ix["Evidence Matrix ID"]]))
    (A if grp=="A" else B).append(rec)
rnd=random.Random(SEED); sa=rnd.sample(A,min(N_A,len(A))); sb=rnd.sample(B,min(N_B,len(B)))
S=sa+sb; rnd.shuffle(S)
for i,s in enumerate(S,1): s["sample_id"]=f"R2-{i:03d}"
# blinded sheet
wb=openpyxl.Workbook(); ws=wb.active; ws.title="Instructions"
inst=["Independent second screening — title and abstract only",
"Topic: depression detection from Arabic social-media text.",
"For each record on the sheet 'Records', read the title and abstract only and choose Include or Exclude in column F.",
"",
"INCLUDE only if ALL THREE hold (judged from the title and abstract):",
"1. DEPRESSION is a target of the study (a depression label, class, score or symptom set). Not enough: general 'mental health', emotion or sentiment only.",
"2. ARABIC text is the data (Arabic or dialect tweets, posts, forum text, or a translated-to-Arabic dataset).",
"3. The data are written TEXT from social media or online sources, and the study builds, evaluates or analyses an automated method or dataset for it.",
"",
"EXCLUDE if any of the following:",
"- the target is suicide only, anxiety/PTSD/OCD only, emotion only, sentiment only, cyberbullying or hate speech;",
"- the data are speech/audio, video or images;",
"- the study is clinical, a questionnaire/psychometric study, or a survey of people (not text data);",
"- the data are not Arabic (for example English only);",
"- the abstract does not clearly show all three conditions: when in doubt, choose Exclude.",
"",
"Rules: work alone; do not search the web for the records; do not ask anyone; use only what is written on the sheet.",
"Do not try to guess what the first reviewer decided. The proportion of Include/Exclude is not stated.",
"Column G is optional: write a short reason when unsure.",
"Return the completed workbook unchanged in structure (do not sort, delete or add rows)."]
for i,t in enumerate(inst,1): ws.cell(i,1,t)
ws.column_dimensions["A"].width=140
ws2=wb.create_sheet("Records"); ws2.append(["Sample ID","Year","Title","Abstract","Authors","Decision (Include / Exclude)","Optional note"])
for s in S: ws2.append([s["sample_id"],s["year"],s["title"],s["abstract"],s["authors"],None,None])
for c,w in zip("ABCDEFG",(10,7,60,110,40,22,40)): ws2.column_dimensions[c].width=w
from openpyxl.styles import Alignment
for row in ws2.iter_rows(min_row=2):
    for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
from openpyxl.worksheet.datavalidation import DataValidation
dv=DataValidation(type="list",formula1='"Include,Exclude"',allow_blank=True); ws2.add_data_validation(dv); dv.add(f"F2:F{len(S)+1}")
ws2.freeze_panes="A2"
wb.save(OUT+"/Second_Reviewer_Sample_BLINDED_20261017.xlsx")
# key (separate, not for the reviewer)
with open(OUT+"/PRIVATE_KEY_do_not_share_20261017.csv","w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["sample_id","master_no","stratum","first_reviewer_status","evidence_matrix_id"])
    for s in sorted(S,key=lambda x:x["sample_id"]): w.writerow([s["sample_id"],s["master_no"],"A_manual_excluded" if s["group"]=="A" else "B_advanced_to_full_text",s["status"],s["em_id"]])
meta=dict(seed=SEED,universe_A_with_abstract=len(A),universe_B_with_abstract=len(B),sampled_A=len(sa),sampled_B=len(sb),total=len(S),dropped=drop,previously_sampled_titles_excluded=len(prev))
json.dump(meta,open(OUT+"/sample89_sampling_metadata.json","w"),indent=1); print(meta)

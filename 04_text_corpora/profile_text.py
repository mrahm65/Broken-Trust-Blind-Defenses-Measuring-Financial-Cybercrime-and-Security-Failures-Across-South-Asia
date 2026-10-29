import pandas as pd,os,re,unicodedata,itertools,json
W=os.path.expanduser('~/w'); R={}
def norm(s): 
    s=unicodedata.normalize('NFKC',str(s)).lower(); s=re.sub(r'\d','0',s); s=re.sub(r'\W+',' ',s).strip(); return s
P={'FSD':W+'/t4/Financial scams detection dataset/Financial scams detection dataset.csv',
'BTTC':W+'/t6/BTTC - A Bangla Tri-class Text Corpus for Spam, Ha/BTTC.csv',
'BengaliSMS':W+'/t7/bengali-sms-smishing-dataset/csv/full_dataset.csv',
'Bangalabarta_clean':W+'/t8/banglabarta_clean/bangla_sms_clean.csv',
'Bangalabarta_raw':W+'/t8/banglabarta_dataset (1).csv',
'BanglaPhish':W+'/t9/9_BanglaPhish-2026/BanglaPhish-2026_v1.0_MASTER.csv',
'PhishBD':W+'/t5/PhishBD_2026/PhishBD_2026_73_features.csv'}
D={}
for k,p in P.items():
    df=pd.read_csv(p,low_memory=False); D[k]=df
    print('\n##',k,df.shape); print('cols:',list(df.columns)[:12])
    print('dup rows:',int(df.duplicated().sum()))
txtcol={}
for k,df in D.items():
    if k=='PhishBD': continue
    c=[c for c in df.columns if df[c].dtype==object]
    # choose longest-mean string col
    best=max(c,key=lambda c:df[c].astype(str).str.len().mean()); txtcol[k]=best
    lab=[x for x in df.columns if re.search(r'label|class|categor|type|target',x,re.I) and x!=best]
    print(k,'text col:',best,'| label cols:',lab)
    for l in lab[:2]: print(df[l].value_counts(dropna=False).head(8).to_dict())
    print('exact dup texts:',int(df[best].duplicated().sum()),'| normalized dup texts:',int(df[best].map(norm).duplicated().sum()))
S={k:set(D[k][txtcol[k]].map(norm)) for k in txtcol}
print('\n== normalized text overlap (unique texts) ==')
for a,b in itertools.combinations(S,2):
    i=len(S[a]&S[b])
    if i: print(f'{a} ∩ {b}: {i}  ({i/len(S[a]):.1%} of {a}, {i/len(S[b]):.1%} of {b})')
pb=D['PhishBD']; print('\nPhishBD cols',pb.shape[1]); lab=[c for c in pb.columns if re.search(r'label|class|status|phish|target',c,re.I)]; print(lab)
for l in lab[:3]: print(pb[l].value_counts().to_dict())
uc=[c for c in pb.columns if re.search(r'url',c,re.I)]; print('url cols',uc)
if uc: print('dup urls',int(pb[uc[0]].duplicated().sum()))

import pandas as pd, re, os, glob, sys, csv
W=os.path.expanduser('~/w'); out='grab_02'
KW=re.compile(r'fraud|scam|scammer|cheat|trick|decei|impersonat|phish|otp|pin\b|password|hack|steal|stolen|lost money|loss|complain|redress|dispute|agent|overcharg|extra (fee|charge)|unauthori|wrong number|refund|recover|police|report|trust|secur|privacy|hidden|shar',re.I)
def prof(path,name,reader):
    df,labs,vlab=reader(path)
    rows=[]
    for c in df.columns:
        s=df[c]; rows.append([name,c,labs.get(c,''),str(s.dtype),int(s.notna().sum()),int(s.nunique(dropna=True)),bool(KW.search(c+' '+str(labs.get(c,''))))])
    return df,rows
def dta(path):
    it=pd.read_stata(path,iterator=True,convert_categoricals=False)
    df=it.read(); labs=it.variable_labels(); return df,labs,None
def csvr(path):
    df=pd.read_csv(path,low_memory=False); return df,{},None
jobs=[('IPA2025_BGD',glob.glob(W+'/ipa25/FCPS_Bangladesh_2025.dta')[0],dta),
('IPA2021_BGD',W+'/ipa21/bangladesh_anonymized.dta',dta),
('Findex2025_BGD',glob.glob(W+'/fx25/*.csv')[0],csvr),
('Findex2021_BGD',glob.glob(W+'/fx21/*.csv')[0],csvr),
('TCI2022_BGD',glob.glob(W+'/tci/**/TCI_Fieldwork_2022_Bangladesh.csv',recursive=True)[0],csvr),
('TCI2023_BGD',glob.glob(W+'/tci/**/TCI_Fieldwork_2023_Bangladesh.csv',recursive=True)[0],csvr)]
allrows=[];summ=[]
for name,p,rd in jobs:
    try:
        df,rows=prof(p,name,rd); allrows+=rows
        summ.append([name,len(df),df.shape[1],int(df.duplicated().sum()),sum(r[-1] for r in rows),int((df.notna().sum()==0).sum())])
        print(summ[-1])
    except Exception as e: print(name,'ERR',e)
w=csv.writer(open(out+'/survey_variable_crosswalk.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['dataset','variable','label','dtype','n_nonnull','n_unique','keyword_hit']); w.writerows(allrows)
w=csv.writer(open(out+'/survey_summary.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['dataset','rows','cols','dup_rows','keyword_vars','empty_cols']); w.writerows(summ)

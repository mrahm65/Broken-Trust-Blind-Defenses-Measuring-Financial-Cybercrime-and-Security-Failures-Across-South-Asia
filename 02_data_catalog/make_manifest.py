import os,hashlib,zipfile,csv,sys,collections,time
root='.'; out='grab_01'
rows=[];zrows=[]
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<22),b''): h.update(b)
    return h.hexdigest()
files=[]
for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if x not in('grab_01','.cache')]
    for f in fs: files.append(os.path.join(d,f))
files.sort()
import json,time
T0=time.time(); cp=out+'/cache.json'
cache=json.load(open(cp)) if os.path.exists(cp) else {}
log=open(out+'/progress.log','a')
for i,p in enumerate(files):
    s=os.path.getsize(p); ext=os.path.splitext(p)[1].lower()
    if p in cache and cache[p]['s']==s:
        h=cache[p]['h']
    else:
        if time.time()-T0>140: continue
        h=sha(p); cache[p]={'s':s,'h':h}; json.dump(cache,open(cp,'w'))
    n=''; 
    if ext=='.zip':
        try:
            zf=zipfile.ZipFile(p); inf=[x for x in zf.infolist() if not x.is_dir()]
            n=len(inf)
            for x in inf: zrows.append([p,x.filename,x.file_size,format(x.CRC,'08x')])
        except Exception as e: n='ERR '+str(e)[:60]
    rows.append([p[2:],ext,s,h,n])
    log.write(f'{i+1}/{len(files)} {p}\n'); log.flush()
if len(rows)<len(files): print('PARTIAL',len(rows),len(files)); sys.exit()
w=csv.writer(open(out+'/file_manifest.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['path','ext','bytes','sha256','zip_members']); w.writerows(rows)
w=csv.writer(open(out+'/zip_members.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['zip','member','bytes','crc32']); w.writerows(zrows)
c=collections.defaultdict(list)
for r in rows:
    if r[3]: c[r[3]].append(r[0])
with open(out+'/duplicate_files.txt','w') as f:
    for h,v in c.items():
        if len(v)>1: f.write(h+'\n  '+'\n  '.join(v)+'\n')
log.write('DONE\n'); log.close()

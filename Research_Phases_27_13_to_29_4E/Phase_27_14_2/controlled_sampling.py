"""Phase 27.14.2. Offline sampling core, synthetic-only command line.
No real-data command, seed generation, reviewer assignment or evidence export.
Python 3.10+ standard library.
"""
import argparse, csv, hashlib, hmac, json
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from verify_frozen_plan import verify_files, read_frozen, KEYS, COUNTS
from plan_group_aware_annotation import group_stratum, eligible_rows
from stage_mfs_candidates import checked_output

HERE=Path(__file__).resolve().parent
VERSION="D8.2D.27.14.2-HMAC-SHA256-FY-v1"
SYNTH_SEED=hashlib.sha256(b"Phase 27.14.2 synthetic demonstration seed only").digest()
SYNTH_ID_KEY=hashlib.sha256(b"Phase 27.14.2 synthetic opaque ID demo only").digest()

def require(ok,msg):
    if not ok: raise ValueError(msg)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def plan():
    prior=HERE/"Phase_27_13K_Input_Aggregate.json"
    table=HERE/"Phase_27_13L_Frozen_Stratum_Allocation.csv"
    verify_files(prior,table)
    return {tuple(r[k] if k!=KEYS[-1] else r[k]=="True" for k in KEYS):r for r in read_frozen(table)}

def domain(*parts):
    return json.dumps([VERSION,*parts],ensure_ascii=True,separators=(",",":")).encode("ascii")

class Stream:
    """Domain-separated HMAC counter stream with rejection sampling."""
    def __init__(self,seed,context):
        require(isinstance(seed,bytes) and len(seed)==32,"Require 256-bit seed")
        self.seed=seed; self.context=context; self.counter=0
    def below(self,n):
        require(type(n)==int and 0<n<=2**256,"Invalid range")
        top=2**256-(2**256%n)
        while True:
            b=hmac.digest(self.seed,self.context+b"\0"+self.counter.to_bytes(16,"big"),"sha256")
            self.counter+=1; x=int.from_bytes(b,"big")
            if x<top:return x%n

def choose(values,n,seed,context):
    """Uniform without replacement via partial Fisher-Yates on sorted unique values."""
    a=sorted(values)
    require(len(a)==len(set(a)) and 0<=n<=len(a),"Invalid sample universe")
    if n==len(a):return a  # certainty stratum
    s=Stream(seed,context)
    for i in range(n):
        j=i+s.below(len(a)-i);a[i],a[j]=a[j],a[i]
    return a[:n]

def prepare(rows,diagnostic,allocation):
    """Reconcile all group/row/eligibility counts; no selection or persistent data."""
    gs=defaultdict(list); exact_owner={}; locs=set()
    for r in rows:
        require(r["coarse"] and r["exact"] and r["expanded"]>=r["locked"],"Invalid row")
        loc=(r["dataset"],r["row"])
        require(loc not in locs,"Duplicate row locator");locs.add(loc)
        old=exact_owner.setdefault(r["exact"],r["coarse"])
        require(old==r["coarse"],"Exact key crosses reference groups")
        gs[r["coarse"]].append(r)
    require(diagnostic in gs,"Diagnostic group missing")
    diag=gs.pop(diagnostic)
    require(group_stratum(diag)==("nonkeyword","BTTC","ham","sms",False),
            "Diagnostic identity changed")
    require(len(diag)==len({r["exact"] for r in diag})==2174,"Diagnostic frame mismatch")
    strata=defaultdict(dict); counts=defaultdict(Counter)
    for g,rr in gs.items():
        k=group_stratum(rr); elig=eligible_rows(rr,k)
        require(bool(elig),"Empty eligible group")
        exact=defaultdict(list)
        for r in elig:exact[r["exact"]].append((r["dataset"],r["row"]))
        strata[k][g]=exact
        counts[k].update(groups=1,all_rows=len(rr),all_exact_keys=len({r["exact"] for r in rr}),
            eligible_rows=len(elig),eligible_exact_keys=len(exact),
            locked_rows=sum(r["locked"] for r in rr),
            expanded_only_rows=sum(r["expanded"] and not r["locked"] for r in rr),
            nonkeyword_rows=sum(not r["expanded"] for r in rr))
    require(set(strata)==set(allocation),"Stratum mismatch")
    for k,v in allocation.items():
        require(all(counts[k][c]==int(v[c]) for c in COUNTS),"Frozen count mismatch")
        require(1<=int(v["planned_groups"])<=len(strata[k]),"Invalid allocation")
    dex=defaultdict(list)
    for r in diag:dex[r["exact"]].append((r["dataset"],r["row"]))
    return strata,dex

def select(strata,dex,allocation,seed,id_key):
    """Pure sampling core. Returns restricted in-memory selection and mapping.
    Only synthetic inputs are passed by this delivered CLI."""
    require(isinstance(id_key,bytes) and len(id_key)==32 and id_key!=seed,"Separate 256-bit ID key required")
    sampled=[]
    def entry(role,k,g,e,locators,N,n,M,prob):
        sampled.append(dict(role=role,stratum=k,group=g,exact=e,
            locators=sorted(locators),N=N,n=n,M=M,group_probability=str(Fraction(n,N)) if N else None,
            group_weight=str(Fraction(N,n)) if N else None,
            key_probability=str(prob) if prob else None,key_weight=str(1/prob) if prob else None))
    for k,groups in sorted(strata.items()):
        N=len(groups);n=int(allocation[k]["planned_groups"])
        for g in choose(groups,n,seed,domain("PSU",k)):
            keys=groups[g];M=len(keys)
            e=choose(keys,1,seed,domain("SSU",k,g))[0]
            entry("PRIMARY",k,g,e,keys[e],N,n,M,Fraction(n,N*M))
    for e in choose(dex,5,seed,domain("DIAGNOSTIC")):
        # No primary design weights for diagnostic items.
        entry("DIAGNOSTIC",None,None,e,dex[e],None,None,len(dex),None)
    # Assign opaque IDs by independent keyed pseudorandom stream, not text hashes.
    for i,r in enumerate(sampled):
        r["candidate_id"]=hmac.digest(id_key,domain("OPAQUE_ID",i),"sha256")[:16].hex()
    require(len({r["candidate_id"] for r in sampled})==len(sampled),"ID collision")
    require(len({r["exact"] for r in sampled})==len(sampled),"Duplicate sampled exact key")
    require(len({r["group"] for r in sampled if r["role"]=="PRIMARY"})==119,"Primary group duplication")
    require(len(sampled)==124,"Unexpected sample count")
    return sampled

def synthetic_fixture(allocation):
    """Construct only artificial row/key identifiers with frozen structural counts."""
    rows=[]; seq=0
    def add(g,e,k,label=None):
        nonlocal seq
        seq+=1
        pool,src,lab,ch,_=k
        rows.append(dict(coarse=g,exact=e,dataset=src,row=seq,label=label or lab,
            meta={} if ch=="ABSENT" else {"source":ch},
            locked=pool=="locked",expanded=pool!="nonkeyword"))
    for i,(k,v) in enumerate(sorted(allocation.items())):
        N=int(v["groups"]);E=int(v["all_exact_keys"]);R=int(v["all_rows"])
        minimum=2 if k[2]=="MIXED" else 1
        require(E>=minimum*N and R>=E,"Invalid synthetic fixture counts")
        keys=[]
        # Distribute excess exact keys and duplicate rows deterministically.
        for gidx in range(N):
            g=f"SYNTH_GROUP_{i:02d}_{gidx:05d}"
            m=minimum+(E-minimum*N)//N+(gidx<(E-minimum*N)%N)
            for j in range(m):
                e=f"{g}_KEY_{j:04d}"
                lab=("ham" if j%2==0 else "spam") if k[2]=="MIXED" else k[2]
                add(g,e,k,lab);keys.append((g,e,lab))
        for j in range(R-E):
            g,e,lab=keys[j%len(keys)];add(g,e,k,lab)
    d="SYNTH_DIAGNOSTIC_GROUP"
    for j in range(2174):add(d,f"SYNTH_DIAGNOSTIC_KEY_{j:04d}",("nonkeyword","BTTC","ham","sms",False))
    return rows,d

def synthetic_run():
    a=plan();rows,d=synthetic_fixture(a);strata,dex=prepare(rows,d,a)
    sampled=select(strata,dex,a,SYNTH_SEED,SYNTH_ID_KEY)
    actual=Counter(r["stratum"] for r in sampled if r["role"]=="PRIMARY")
    require(all(actual[k]==int(v["planned_groups"]) for k,v in a.items()),"Allocation not preserved")
    return sampled,dict(phase="D8.2D.27.14.2",status="SYNTHETIC_VALIDATION_COMPLETE",
        algorithm=VERSION,synthetic_frame_rows=len(rows),synthetic_reference_groups=sum(map(len,strata.values()))+1,
        frozen_strata_validated=len(strata),synthetic_primary_groups=sum(actual.values()),
        synthetic_diagnostic_keys=sum(r["role"]=="DIAGNOSTIC" for r in sampled),
        synthetic_primary_pool_counts=dict(Counter(r["stratum"][0] for r in sampled if r["role"]=="PRIMARY")),
        synthetic_unique_exact_keys=len({r["exact"] for r in sampled}),
        synthetic_unique_opaque_ids=len({r["candidate_id"] for r in sampled}),
        synthetic_group_weight_sum=str(sum(Fraction(r["group_weight"]) for r in sampled if r["role"]=="PRIMARY")),
        synthetic_exact_crossings=0,synthetic_primary_group_duplicates=0,real_source_files_read=0,
        actual_sample_drawn=False,actual_reviewer_packets_created=False,human_labels=0,detection_metrics=0,release_authorized=False,
        frozen_table_sha256=digest(HERE/"Phase_27_13L_Frozen_Stratum_Allocation.csv"))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True,help="New directory outside a Git checkout")
    args=p.parse_args()
    try:
        out=checked_output(args.out)
        _,s=synthetic_run()
        out.mkdir(parents=True,exist_ok=False)
        (out/"Phase_27_14_2_Synthetic_Sampling_Summary.json").write_text(json.dumps(s,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(s,indent=2))
    except (OSError,ValueError,KeyError,TypeError) as e:p.error(str(e))
if __name__=="__main__":main()

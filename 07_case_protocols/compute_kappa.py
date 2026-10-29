import pandas as pd,sys
# usage: python3 compute_kappa.py agreement.csv   (columns: case_id,coder_A,coder_B)
d=pd.read_csv(sys.argv[1]).dropna(subset=['coder_A','coder_B'])
n=len(d); po=(d.coder_A==d.coder_B).mean()
cats=set(d.coder_A)|set(d.coder_B)
pe=sum((d.coder_A==c).mean()*(d.coder_B==c).mean() for c in cats)
k=(po-pe)/(1-pe) if pe<1 else float('nan')
print(f'n={n} agreement={po:.3f} expected={pe:.3f} cohen_kappa={k:.3f}')
print('Caution: kappa is unstable with skewed categories or n<30; report percent agreement too.')

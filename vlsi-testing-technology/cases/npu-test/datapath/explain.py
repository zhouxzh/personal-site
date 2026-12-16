"""Explain every undetected product fault. Each of eight inputs varies independently."""
import csv,itertools
from collections import Counter
from pathlib import Path
out=Path('results/datapath')
rows=[list(map(int,s.split())) for s in Path('networks/digits/digits.txt').read_text().splitlines()]
images=[x[1:65] for x in rows[11:]]
faults=[f for f in csv.DictReader((out/'sites.csv').open()) if f['node']=='product']
assert len(images)==360 and len(faults)==2560
def parameters(f):
    r,c,b,v=int(f['row']),int(f['col']),int(f['bit']),int(f['type'][-1])
    return r,c,b,v,rows[c][1+r::8]
def activations(f,pixels):
    r,c,b,v,w=parameters(f)
    return sum(((a*x>>b)&1)!=v for a,x in zip(w,pixels[r::8]))
def detected(f,a):
    return (a<<int(f['bit']))%65536!=0
def possible(f):
    r,c,b,v,w=parameters(f)
    counts={0}
    for a in w:
        choices={int(((a*x>>b)&1)!=v) for x in range(17)}
        counts={i+j for i in counts for j in choices}
    return counts
miss=[]
with (out/'blind.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['bit','stuck','row','col','test_counts','all_counts','reason','detectable'])
    for fault in faults:
        observed=Counter(activations(fault,x) for x in images)
        assert sum(n for a,n in observed.items() if detected(fault,a))==int(fault['images_with_score_error'])
        if int(fault['images_with_score_error']):continue
        r,c,b,v,_=parameters(fault)
        reach=possible(fault)
        assert set(observed)<=reach
        testable=any(detected(fault,a) for a in reach)
        if testable:miss.append(fault)
        w.writerow([b,v,r,c,' '.join(map(str,sorted(observed))),' '.join(map(str,sorted(reach))),
            'inactive' if max(observed)==0 else 'wrap',int(testable)])
# Search the whole input domain for one image covering the remaining low-bit SA0s.
# For b<=4 a nonzero count cannot wrap. Each input contributes a detection bitmask.
assert all(parameters(f)[2]<=4 and parameters(f)[3]==0 for f in miss)
reachable={0:[0]*64}
for j in range(64):
    values={}
    for value in range(17):
        x=[0]*64
        x[j]=value
        mask=sum(1<<i for i,f in enumerate(miss) if activations(f,x)>0)
        values.setdefault(mask,value)
    for mask,x in list(reachable.items()):
        for added,value in values.items():
            reachable.setdefault(mask|added,x[:j]+[value]+x[j+1:])
target=(1<<len(miss))-1
if target in reachable:
    patterns=[reachable[target]]
else:
    a,b=next((a,b) for a in reachable for b in reachable if a|b==target)
    patterns=[reachable[a],reachable[b]]
remaining=set(range(len(miss)))
with (out/'synthetic.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['pattern','newly_detected','pixels_row_major'])
    for i,x in enumerate(patterns):
        hits={k for k in remaining if detected(miss[k],activations(miss[k],x))}
        w.writerow([i,len(hits),' '.join(map(str,x))])
        remaining-=hits
assert not remaining
print(Counter((r['reason'],r['detectable']) for r in csv.DictReader((out/'blind.csv').open())))
print('reachable detection masks',len(reachable),'maximum hits',max(bin(m).count('1') for m in reachable))
print((out/'synthetic.csv').read_text())
import subprocess as sp
source=Path(__file__).resolve().parent/'synthetic.cpp'
sp.run(['g++','-O3','-std=c++17','-Wall','-Ibuild/datapath','-Imodels/npu',str(source),'-o','build/datapath/synthetic'],check=True)
vectors=''.join(' '.join(map(str,x))+'\n' for x in patterns)
native=sp.check_output(['build/datapath/synthetic'],input=vectors,text=True).splitlines()
assert len(native)==len(patterns)
for line,x in zip(native,patterns):
    assert line==''.join(str(int(detected(f,activations(f,x)))) for f in faults)
print('Synthetic native replay passed.')

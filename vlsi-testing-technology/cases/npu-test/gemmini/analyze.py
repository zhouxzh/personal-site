import csv,gzip,re,sys
from pathlib import Path
base=Path(__file__).resolve().parent
gold=list(csv.reader((base/'gold.csv').read_text().splitlines()))[1:]
labels=[int(r[1]) for r in gold]
truth=[list(map(int,r[2:])) for r in gold]
def data(mode,idx):
    path=base/'logs'/f'{mode}-{idx:03}.gz'
    s=gzip.decompress(path.read_bytes()).decode()
    assert '$finish' in s and 'FAILED' not in s
    rows=[r.split() for r in s.splitlines() if r.startswith('ACC ')]
    assert len(rows)==360 and all(len(r)==18 for r in rows)
    def signed(v):return (int(v,16)+2**31)%2**32-2**31
    z=[[signed(v) for v in r[2:]] for r in rows]
    assert all(not any(r[10:]) for r in z)
    pe=list(map(int,re.search(r'^PESTAT (.*)',s,re.M)[1].split()))
    assert pe[0]==idx
    mem={int(r[0]):list(map(int,r[1:])) for r in re.findall(r'^MEMSTAT (\d+) (\d+) (\d+) (\d+)',s,re.M)}
    return [r[:10] for r in z],[int(r[1]) for r in rows],pe,mem
def top(row):return row.index(max(row))
ref=[top(r) for r in truth]
assert sum(y==l for y,l in zip(ref,labels))==344
for mode in ['ws','os']:
    z,b,pe,mem=data(mode,0)
    assert z==truth
    print(mode,'clean matched',sum(b),pe,mem)

def wrap(v):return (v+2**31)%2**32-2**31
def save(name,rows):
    with (base/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def checksum(z):
    h=0
    for row in z:
        for v in row:h=((h*16777619)^v)&0xffffffff
    return h
parts=[list(map(int,r[1:])) for r in list(csv.reader((base/'segments.csv').read_text().splitlines()))[1:]]
assert len(parts)==360 and all(sum(p)==r[3] for p,r in zip(parts,truth))
assert checksum(truth)==1048214491 and ref.count(3)==38 and labels.count(3)==37
partial='--partial' in sys.argv
records=[];examples=[]
for mode in ['ws','os']:
    clean,banks,clean_pe,clean_mem=data(mode,0)
    assert banks==[int(mode=='os' or i//16%2==0) for i in range(360)]
    for idx in range(1,129):
        if partial and not (base/'logs'/f'{mode}-{idx:03}.gz').exists():continue
        z,b,pe,mem=data(mode,idx)
        assert b==banks and pe[1]==clean_pe[1] and mem[0]==clean_mem[0]
        assert (mem[1][0],mem[1][2])==(clean_mem[1][0],clean_mem[1][2])
        assert all(a[:3]+a[4:]==r[:3]+r[4:] for a,r in zip(z,truth))
        ispe=idx<=64
        bit=(idx-1)%64//2
        sa=(idx-1)%2
        site='c1' if ispe else 'sram'
        if ispe:
            assert mem[1][1]==0
            if mode=='ws' and bit>=8:assert z==truth
        else:
            assert pe[2]==0
            # Independent integer replay including intermediate feedback and final read.
            changes=0
            for i,p in enumerate(parts):
                if not b[i]:
                    assert z[i]==truth[i]
                    continue
                v=p[0]
                for term in (p[1:] if mode=='ws' else [sum(p[1:])])+[0]:
                    u=wrap((v | (1<<bit)) if sa else v & ~(1<<bit))
                    changes+=int(u!=v)
                    v=wrap(u+term)
                assert v==z[i][3],(mode,idx,i,v,z[i][3])
            assert changes==mem[1][1]
        pred=[top(r) for r in z]
        changed=[i for i in range(360) if truth[i]!=z[i]]
        flipped=[i for i in changed if pred[i]!=ref[i]]
        lost=[i for i in flipped if ref[i]==labels[i]]
        fixed=[i for i in flipped if pred[i]==labels[i]]
        correct=sum(t==u for t,u in zip(pred,labels))
        assert correct==344-len(lost)+len(fixed)
        h=checksum(z)
        if not partial and idx in [32,96]:
            log=(base/'cross'/f'{mode}-{idx}.txt').read_text()
            expected=f'RESULT Digits {mode.upper()} correct={correct}/360 mismatch={len(changed)}/3600 predictions_changed={len(flipped)} padding_errors=0 checksum={h} '
            assert expected in log,(expected,log)
        key=dict(flow=mode,site=site,bit=bit,sa=sa,id=idx)
        records.append(dict(**key,opportunities=pe[1] if ispe else mem[1][0],activated=pe[2] if ispe else mem[1][1],scores=len(changed),flips=len(flipped),lost=len(lost),fixed=len(fixed),wrong_to_wrong=len(flipped)-len(fixed)-len(lost),predicted3=pred.count(3),correct=correct,accuracy_pct=round(correct/3.6,6),peak=max(abs(a[3]-r[3]) for a,r in zip(z,truth)),checksum=h))
        for i in sorted(set([0,1]+lost[:1]+fixed[:1])):
            examples.append(dict(**key,image=i,label=labels[i],clean=ref[i],faulty=pred[i],normal3=truth[i][3],faulty3=z[i][3],winner_score=max(truth[i])))
if not partial:
    assert len(records)==256 and len(list((base/'logs').glob('*.gz')))==258
    save('scan.csv',records)
    save('examples.csv',examples)
summary=[]
for site in ['c1','sram']:
    for mode in ['ws','os']:
        group=[r for r in records if r['site']==site and r['flow']==mode]
        if not group:continue
        n=len(group)
        worst=min(group,key=lambda r:r['correct'])
        rec=dict(site=site,flow=mode,n=n,average=round(sum(r['correct'] for r in group)/(n*3.6),6),minimum=worst['correct'],worst_bit=worst['bit'],sa=worst['sa'],activated=sum(r['activated']>0 for r in group),score_sites=sum(r['scores']>0 for r in group),flip_sites=sum(r['flips']>0 for r in group),at_least_95=sum(r['correct']>=342 for r in group),mean_flips=round(sum(r['flips'] for r in group)/n,4))
        print(*rec.values())
        summary.append(rec)
if not partial:save('summary.csv',summary)
if not partial:
    # Two different sign-bit faults alias in this rolling signature.
    a=data('ws',127)[0]
    b=data('ws',128)[0]
    diffs=[(x[3]^y[3])&0xffffffff for x,y in zip(a,b)]
    assert diffs.count(0x80000000)==184 and diffs.count(0)==176
    assert a!=b and checksum(a)==checksum(b)==3195698139

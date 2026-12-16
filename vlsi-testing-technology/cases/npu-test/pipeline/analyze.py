"""Verify archived post-route and RTL evidence, then derive the two CSVs."""
import csv,json
from pathlib import Path
remote=Path('results/pipeline').is_dir()
root=Path('results/pipeline' if remote else 'results')
src=Path('results' if remote else '..')
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def faults(p):
    rows=read(p)
    assert len(rows)==5120
    assert [int(row['fault']) for row in rows]==list(range(1,5121))
    return {int(row['fault']):(int(row['correct']),int(row['checksum'])) for row in rows}
def net(v):
    d=Path('build/pipeline')/v
    m=json.loads((d/'net.json').read_text())
    cells=next(m['cells'] for m in m['modules'].values() if len(m['cells'])>500)
    outputs=set()
    groups={'A':16,'protected_bits.B':8,'protected_bits.C':8}
    if v=='safe':groups.update(PA=16,PB=9,PC=9)
    for r in range(8):
        for c in range(10):
            for name,n in groups.items():
                for k in range(n):
                    ff=cells[f'row[{r}].col[{c}].pe.{name}.bits[{k}].ff']
                    assert ff['type']=='TRELLIS_FF'
                    outputs.add(ff['connections']['Q'][0])
    assert len(outputs)==80*sum(groups.values())
    for seed in (1,2,3):
        assert (d/f's{seed}.cfg').stat().st_size and 'Program finished normally.' in (d/f's{seed}.log').read_text()
def analyze():
    golden=(344,1048214491)
    records={}
    for line in (root/'clean.log').read_text().splitlines():
        v,tag,z,n,right,checksum=line.split()
        assert tag=='RESULT' and int(z)==0 and (int(right),int(checksum))==golden
        assert int(n)==(297 if v=='base' else 305)*360
        records[v]=int(n)//360
    assert len(records)==5
    old=read(src/('cycles/tmr/replay.csv' if remote else 'cycles/results/tmr/replay.csv'))
    acc={int(r['fault']):(int(r['correct']),int(r['checksum'])) for r in old if r['H']=='8'}
    assert len(acc)==2560
    oracle=faults(root/'oracle.csv')
    assert all(oracle[k]==r for k,r in acc.items())
    summary=[]; runs=[]; bits=[]
    for v in ['base','pipe','safe']:
        if remote:net(v)
        period=records[v]
        fi=acc if v=='base' else faults(root/v/'faults.csv')
        if v!='base':
            for k,val in fi.items():
                protected=v=='safe' and k>2560 and (k-1)//2%16>=7
                assert val==(golden if protected else oracle[k]),(v,k,val,oracle[k])
            spots=(root/v/'array.log').read_text().splitlines()
            assert {int(l.split()[1]) for l in spots}=={1,80,2560,2561,2640,2734,4090,5120}
            for line in spots:
                _,k,n,right,checksum=line.split()
                assert int(n)==360*period and fi[int(k)]==(int(right),int(checksum))
            for b in range(16):
                vals=[(r[0],k) for k,r in fi.items() if k>2560 and (k-1)//2%16==b]
                assert len(vals)==160
                minimum,site=min(vals)
                bits.append(dict(variant=v,bit=b,minimum=minimum,fault=site))
        worst=min(x[0] for x in fi.values())
        assert all(fi[k]==r for k,r in acc.items())
        samples=[]
        for seed in (1,2,3):
            j=json.loads((root/v/f's{seed}.json').read_text())
            if v=='base':
                prev=src/('pnr/h8' if remote else 'pnr/results/h8')/f's{seed}.json'
                assert j['fmax']==json.loads(prev.read_text())['fmax']
            clock,=j['fmax'].values()
            mhz=clock['achieved']
            path,=[p['path'] for p in j['critical_paths'] if p['from']==p['to'] and p['from'].startswith('posedge')]
            t=sum(k['delay'] for k in path)
            route=sum(k['delay'] for k in path if k['type']=='routing')
            assert clock['constraint']==100 and abs(t-1000/mhz)<0.002
            ff,comb,dsp=[j['utilization'][k]['used'] for k in ('TRELLIS_FF','TRELLIS_COMB','MULT18X18D')]
            assert (ff,comb,dsp)=={'base':(4224,2266,80),'pipe':(5504,2266,80),'safe':(6944,2986,80)}[v]
            samples.append(dict(variant=v,seed=seed,cycles=period,MHz=mhz,ns=t,slack_ns=10-t,
                route_ns=route,logic_ns=t-route,FF=ff,COMB=comb,DSP=dsp,us=period/mhz,
                images_s=1e6*mhz/period,capped_images_s=1e6*min(100,mhz)/period,
                start=path[0]['to']['cell'],end=path[-1]['to']['cell']))
        runs.extend(samples)
        lo,mid,hi=sorted(samples,key=lambda r:r['MHz'])
        summary.append(dict(variant=v,cycles=period,FF=ff,COMB=comb,DSP=dsp,
            min_MHz=lo['MHz'],median_MHz=mid['MHz'],max_MHz=hi['MHz'],
            median_us=mid['us'],median_images_s=mid['images_s'],min_images_s=lo['images_s'],
            capped_images_s=mid['capped_images_s'],faults=len(fi),acc_min=min(a[0] for a in acc.values()),
            worst=worst,worst_pct=worst/3.6,passes=int(worst>=342 and lo['images_s']>=300000)))
    write('summary.csv',summary);write('runs.csv',runs);write('product-bits.csv',bits)
    print((root/'summary.csv').read_text())
if __name__=='__main__':analyze()

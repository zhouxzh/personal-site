"""Run from OpenNPU-VP, or from the archived os directory."""
import csv, json, statistics
from pathlib import Path
root=Path('results/os') if Path('results/os').exists() else Path('results')
pair=root.parent/'pair' if root.name=='os' else Path('../pair/results')
def rows(path):
    with path.open() as f:
        return [{k:(v if k=='bank' else int(v)) for k,v in r.items()} for r in csv.DictReader(f)]
def save(name,data):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)
summary=[]; bits=[]; perf=[]
for v in ('ws','os'):
    os=v=='os'
    for a,p in [(0,0),(8,9),(10,11)]:
        d=root/f'{v}-{a}-{p}'
        sites=rows(d/'sites.csv')
        rtl=rows(d/'faults.csv' if os or a==10 else pair/f'replay-{a}-{p}.csv')
        assert len(sites)==len(rtl)==5120
        if os:
            clean=rows(d/'clean.csv')
            assert [r['batch'] for r in clean]==[1,2,4,8]
            for r in clean:
                assert (r['edges'],r['correct'],r['checksum'])==((228+4*r['batch'])*360//r['batch'],344,1048214491)
        else:
            assert (d/'clean.txt').read_text().strip()=='RESULT 0 109800 344 1048214491'
        for i,(x,y) in enumerate(zip(sites,sorted(rtl,key=lambda r:r['fault'])),1):
            assert x['fault']==y['fault']==i
            assert all(x[k]==y[k] for k in ('correct','checksum'))
            if os:
                assert y['edges']==11700 and y['batch']==8
                assert all(x[k]==y[k] for k in ('score_changed','label_changed','lost','fixed'))
            assert x['exposed']==(45 if os else 360)
            assert x['correct']==344-x['lost']+x['fixed']
            if x['protected']: assert not x['score_changed']
            if a: assert x['correct']==(344 if x['protected'] else base[i-1]['correct'])
        if not a:
            base=sites
            for bank in 'AP':
                for b in range(16):
                    group=[x for x in sites if x['bank']==bank and x['bit']==b]
                    assert len(group)==160
                    bits.append(dict(arch=v,bank=bank,bit=b,worst=min(x['correct'] for x in group)))
        freq=[]; area=[]
        for seed in (1,2,3):
            j=json.loads((d/f's{seed}.json').read_text())
            freq.append(next(iter(j['fmax'].values()))['achieved'])
            area.append([j['utilization'][k]['used'] for k in ['TRELLIS_FF','TRELLIS_COMB','MULT18X18D']])
        assert area[0]==area[1]==area[2] and area[0][2]==80
        def avg(k):return statistics.mean(x[k] for x in sites)
        lo=min(freq);med=statistics.median(freq)
        rec=dict(arch=v,A=a,P=p,mean=avg('correct')/3.6,worst=min(x['correct'] for x in sites),conditional=100*avg('exposed_correct')/avg('exposed'),flip_sites=sum(x['label_changed']>0 for x in sites),**{k:avg(k) for k in ['activated','score_changed','label_changed','lost','fixed']},ff=area[0][0],comb=area[0][1],dsp=80,min_MHz=lo,median_MHz=med)
        summary.append(rec)
        for b in [1,2,4,8]:
            cycles=228+4*b if os else 305*b
            for clock,f in [('fixed',90),('min',lo),('median',med)]:
                perf.append(dict(arch=v,A=a,P=p,batch=b,cycles=cycles,clock=clock,MHz=f,first_us=((229+3*b) if os else 305)/f,batch_us=cycles/f,images_s=b*f*1e6/cycles))
save('summary.csv',summary);save('bits.csv',bits);save('performance.csv',perf)

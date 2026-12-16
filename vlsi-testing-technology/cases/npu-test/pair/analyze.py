"""Analyze two-dimensional TMR sweep. Run at OpenNPU-VP root or in archived pair/."""
from screen import read,write,root,remote,screen
import json
from pathlib import Path

def verify_faults(grid):
    proofs=read(root/'voters.csv')
    assert {(int(r['A']),int(r['P'])) for r in proofs if r['status']=='PASS'}==set(grid)
    assert (root/'full.txt').read_text().strip()=='RESULT 0 109800 344 1048214491'
    def results(path):
        rows=read(path)
        assert [int(r['fault']) for r in rows]==list(range(1,5121))
        return [(int(r['correct']),int(r['checksum'])) for r in rows]
    raw=results(root/'replay-0-0.csv')
    final=results(root/'replay-8-9.csv')
    assert final==results('results/pipeline/safe/faults.csv' if remote else '../pipeline/results/safe/faults.csv')
    # Each single-site fault either reaches the next logic undisturbed by
    # redundant copies, or the majority vote restores the correct word.
    for (a,p),r in grid.items():
        vals=[(344,1048214491) if i//2%16>=16-(a if i<2560 else p) else v for i,v in enumerate(raw)]
        if (a,p)==(8,9):assert vals==final
        counts=[v[0] for v in vals]
        assert (sum(counts),min(counts[:2560]),min(counts[2560:]))==(r['correct'],r['acc_min'],r['prod_min'])
        r['worst_id']=1+counts.index(min(counts))
        assert (r['minimum']>=342)==(a>=8 and p>=9)

def net(a,p):
    cells=next(m['cells'] for m in json.loads(Path(f'build/pair/a{a}p{p}/net.json').read_text())['modules'].values() if len(m['cells'])>500)
    groups={'A':16,'protected_bits.B':a,'protected_bits.C':a,'PA':16,'protect_product.PB':p,'protect_product.PC':p}
    outputs=set()
    for r in range(8):
        for c in range(10):
            for bank,n in groups.items():
                for k in range(n):
                    ff=cells[f'row[{r}].col[{c}].pe.{bank}.bits[{k}].ff']
                    assert ff['type']=='TRELLIS_FF'
                    outputs.add(ff['connections']['Q'][0])
    assert len(outputs)==80*sum(groups.values())
    return len(outputs)

def extract(a,p,seed):
    name=f'a{a}p{p}/s{seed}'
    if remote:
        cfg=Path(f'build/pair/{name}.cfg')
        assert cfg.stat().st_size>0 and 'Program finished normally.' in cfg.with_suffix('.log').read_text()
    j=json.loads((root/(name+'.json')).read_text())
    clock,=j['fmax'].values()
    assert clock['constraint']==100
    f=clock['achieved']
    path,=[e['path'] for e in j['critical_paths'] if e['from']==e['to'] and e['from'].startswith('posedge')]
    t=sum(k['delay'] for k in path)
    assert abs(t-1000/f)<0.002
    route=sum(k['delay'] for k in path if k['type']=='routing')
    ff,comb,dsp=[j['utilization'][k]['used'] for k in ('TRELLIS_FF','TRELLIS_COMB','MULT18X18D')]
    assert (ff,comb,dsp)==(4224+160*(a+p),1626+80*(a+p),80),(a,p,ff,comb,dsp)
    return dict(A=a,P=p,seed=seed,FF=ff,COMB=comb,DSP=dsp,MHz=f,ns=t,slack_ns=10-t,
                route_ns=route,logic_ns=t-route,us=305/f,images_s=1e6*f/305,
                source=path[0]['to']['cell'],sink=path[-1]['to']['cell'])

def mark(rows,tag,speed,eligible):
    feasible=[r for r in rows if eligible(r)]
    def objectives(r):
        return r['correct'],r['minimum'],-r['FF'],-r['COMB'],speed(r)
    for r in rows:
        if not eligible(r):continue
        s=objectives(r)
        winners=[t for t in feasible if objectives(t)!=s and all(i>=j for i,j in zip(objectives(t),s))]
        r[tag]=int(not winners)
        if tag=='front' and winners:r['dominated_by']=min(winners,key=lambda t:t['FF'])['pair']
    print(tag,len(feasible),[r['pair'] for r in feasible if r[tag]])

def analyze():
    screen()
    grid={(int(r['A']),int(r['P'])):{k:(float(v) if k.endswith('pct') else int(v)) for k,v in r.items()} for r in read(root/'accuracy.csv')}
    assert len(grid)==289
    verify_faults(grid)
    nets=read(root/'nets.csv')
    assert len(nets)==72
    assert {(int(r['A']),int(r['P']),int(r['independent_bank_outputs'])) for r in nets}=={
        (a,p,80*(32+2*a+2*p)) for (a,p),r in grid.items() if r['meets_accuracy']}
    records=[]
    for (a,p),r in grid.items():
        r.update(pair=f'{a}+{p}',cost_bits=a+p,status='accuracy',FF='',COMB='',DSP='',min_MHz='',median_MHz='',max_MHz='',us='',images_s='',median_images_s='',pass100='',front='',dominated_by='',median_front='',capped_front='',fixed100_front='')
        if not r['meets_accuracy']:continue
        seeds=[extract(a,p,i) for i in (1,2,3)]
        records+=seeds
        lo,mid,hi=sorted(seeds,key=lambda z:z['MHz'])
        r.update(status='pass' if lo['MHz']>=91.5 else 'timing',FF=lo['FF'],COMB=lo['COMB'],DSP=80,
            min_MHz=lo['MHz'],median_MHz=mid['MHz'],max_MHz=hi['MHz'],us=lo['us'],images_s=lo['images_s'],
            median_images_s=mid['images_s'],pass100=int(lo['MHz']>=100))
    assert len(records)==216
    rows=list(grid.values())
    good=lambda r:r['status']=='pass'
    mark(rows,'front',lambda r:r['min_MHz'],good)
    mark(rows,'median_front',lambda r:r['median_MHz'],lambda r:r['meets_accuracy'] and r['median_MHz']>=91.5)
    mark(rows,'capped_front',lambda r:min(r['min_MHz'],100),good)
    mark(rows,'fixed100_front',lambda r:100,lambda r:r['pass100']==1)
    winners=[r for r in rows if good(r)]
    for key in ('FF','COMB'):
        assert [r['pair'] for r in winners if r[key]==min(w[key] for w in winners)]==['8+9']
    print('100MHz all seeds',sum(r['pass100']==1 for r in rows),'fastest',max(winners,key=lambda r:r['images_s'])['pair'])
    print(grid[8,9])
    write('runs.csv',records)
    write('grid.csv',rows)
    write('front.csv',[r for r in rows if r['front']==1])
if __name__=='__main__':analyze()

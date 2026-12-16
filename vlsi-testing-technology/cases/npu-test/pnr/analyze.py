"""Recompute FPGA data from archived nextpnr JSON and SystemC CSV (stdlib)."""
from pathlib import Path
import csv, json

remote = Path('results/pnr').is_dir()
out = Path('results/pnr' if remote else 'results')
base = Path('results/cycles' if remote else '../cycles/results')
def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def write(name,rows):
    with (out/name).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def check_net(h):
    net=json.loads(Path(f'build/pnr/h{h}/net.json').read_text())
    cells=next(m['cells'] for m in net['modules'].values() if len(m['cells'])>500)
    outputs=set()
    for r in range(8):
        for c in range(10):
            for bank,n in [('A',16),('protected_bits.B',h),('protected_bits.C',h)]:
                for k in range(n):
                    ff=cells[f'row[{r}].col[{c}].pe.{bank}.bits[{k}].ff']
                    assert ff['type']=='TRELLIS_FF'
                    outputs.add(ff['connections']['Q'][0])
    assert len(outputs)==80*(16+2*h)

def extract(h,seed):
    if remote:
        b=Path(f'build/pnr/h{h}')
        assert (b/f's{seed}.cfg').stat().st_size>0
        assert 'Program finished normally.' in (b/f's{seed}.log').read_text()
    j=json.loads((out/f'h{h}/s{seed}.json').read_text())
    clock,=j['fmax'].values()
    assert clock['constraint']==100
    f=clock['achieved']
    path,=[p['path'] for p in j['critical_paths'] if p['from']==p['to'] and p['from'].startswith('posedge')]
    t=sum(e['delay'] for e in path)
    assert abs(t-1000/f)<0.002
    route=sum(e['delay'] for e in path if e['type']=='routing')
    ff,comb,dsp=[j['utilization'][k]['used'] for k in ('TRELLIS_FF','TRELLIS_COMB','MULT18X18D')]
    assert ff==2944+160*h and dsp==80
    return dict(H=h,seed=seed,FF=ff,COMB=comb,DSP=dsp,MHz=f,period_ns=t,
                setup_slack_ns=10-t,route_ns=route,logic_ns=t-route,
                source=path[0]['to']['cell'],sink=path[-1]['to']['cell'],
                via_dsp=int(any('MULT18X18D' in e['to']['cell'] for e in path)))

def dominates(a,b,metric):
    # Higher frequency strictly implies lower latency and higher throughput at fixed cycle count.
    def score(r):
        return (r['correct'],r['minimum'],-r['FF'],-r['COMB'],r[metric])
    x,y=score(a),score(b)
    return x!=y and all(i>=j for i,j in zip(x,y))

def main():
    acc=[r for r in read(base/'tmr/joint.csv') if r['policy']=='parallel']
    allruns,rows=[],[]
    assert len(acc)==17
    for h,a in enumerate(acc):
        assert int(a['H'])==h and int(a['cycles'])==297
        if remote: check_net(h)
        runs=[extract(h,i) for i in (1,2,3)]
        allruns.extend(runs)
        assert len({r['COMB'] for r in runs})==1
        lo,mid,hi=sorted(runs,key=lambda r:r['MHz'])
        f=mid['MHz']
        rows.append(dict(H=h,FF=mid['FF'],COMB=mid['COMB'],DSP=80,seed=mid['seed'],
            min_MHz=lo['MHz'],median_MHz=f,max_MHz=hi['MHz'],pass100=sum(r['MHz']>=100 for r in runs),
            correct=int(a['correct']),minimum=int(a['minimum']),mean_pct=a['mean_pct'],worst_pct=a['worst_pct'],
            us=297/f,images_s=f*1e6/297,min_images_s=lo['MHz']*1e6/297,
            max_images_s=hi['MHz']*1e6/297,clock100_cap_MHz=min(100,f)))
    for key in ['median_MHz','min_MHz','max_MHz','clock100_cap_MHz']:
        for r in rows:
            r[key+'_front']=int(not any(dominates(s,r,key) for s in rows))
        print(key,[r['H'] for r in rows if r[key+'_front']])
    write('runs.csv',allruns)
    write('pareto.csv',rows)
    print('100 MHz passes',sum(r['pass100'] for r in rows),'DSP paths',sum(r['via_dsp'] for r in allruns))
    print('eligible',[r['H'] for r in rows if r['minimum']>=342 and r['images_s']>=300000])
    for r in rows:
        print(r['H'],*[round(r[k],3) for k in ('min_MHz','median_MHz','max_MHz','us','images_s')])
if __name__=='__main__':
    main()

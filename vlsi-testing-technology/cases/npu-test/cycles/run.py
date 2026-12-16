"""Cycle regression and sensitivity sweep. Execute at the OpenNPU-VP root."""
from pathlib import Path
import subprocess as sp,csv,statistics,concurrent.futures
out=Path('results/cycles')
cols='cycles first last insns mmio_read mmio_write loads stores taken mult array_active correct'.split()
ref={(r['cpu'],r['mode']):r for r in csv.DictReader(open('results/architecture/measurements.csv'))}
def run(spec):
    idx,bus,ram,width=spec
    cpu,mode=('none','core') if idx==6 else (['arm','rv64'][idx//3],['scalar','batch','pack'][idx%3])
    default=(bus,ram,width)==(4,2,4)
    prefix=str(out/f'{cpu}-{mode}') if default else '-'
    log=sp.check_output(['build/cycles/sim',str(idx),str(bus),str(ram),str(width),prefix],text=True,stderr=sp.STDOUT)
    record=next(line for line in log.splitlines() if line.startswith('RESULT '))
    data=dict(zip(cols,map(int,record.split()[1:]),strict=True))
    if default:(out/f'{cpu}-{mode}.log').write_text(log)
    assert data['correct']==344
    if idx!=6:
        for key in cols[3:8]:assert data[key]==int(ref[cpu,mode][key]),(spec,key)
    n=data['cycles']
    assert data['array_active']==(0 if mode=='scalar' else 8*(80//width+17))
    if default:
        images=list(csv.DictReader(open(prefix+'-images.csv')))
        intervals=[int(row['interval_cycles']) for row in images]
        assert len(intervals)==360 and sum(intervals)==data['last'] and intervals[0]==data['first']
        assert len(set(intervals[1:]))==1
    return dict(cpu=cpu,mode=mode,bus_cycles=bus,ram_cycles=ram,bytes_per_tick=width,**data,
        first_us=data['first']/100,interval_us=round((data['last']-data['first'])/35900,5),
        mean_us=round(n/36000,6),images_per_second=round(360e8/n,3))
def write(name,rows):
    with (out/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,list(rows[0]));writer.writeheader();writer.writerows(rows)
if __name__=='__main__':
    specs=[(i,4,2,4) for i in range(7)]
    specs+=[(i,d,2,4) for d in (1,10,50,90,91,97,98,100,120,251,252,260,271,272,300) for i in (1,2,4,5)]
    specs+=[(i,4,2,w) for w in (1,8,80) for i in (1,2,4,5,6)]
    specs+=[(i,4,r,4) for r in (1,4) for i in range(6)]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:rows=list(pool.map(run,specs))
    by={(r['cpu'],r['mode'],r['bus_cycles'],r['ram_cycles'],r['bytes_per_tick']):r for r in rows}
    for r in rows:
        a,m,b,d,w=list(r.values())[:5]
        r['speedup_same_cpu']=round(by[a,'scalar',4,d,4]['cycles']/r['cycles'],5) if a!='none' else ''
        if a!='none' and m!='scalar':
            baseline=by[a,m,4,2,4]
            delta=(b-4)*(r['mmio_read']+r['mmio_write'])+(d-2)*(r['loads']+r['stores'])+360*8*(80//w-20)
            assert r['cycles']==baseline['cycles']+delta
    trace=list(csv.DictReader((out/'arm-pack-edges.csv').open()))
    assert len(trace)==296 and sum(int(t['active_pe']) for t in trace)==640
    assert [int(trace[i-1]['partial9']) for i in range(37,297,37)]==[-583,-185,346,3332,3282,3102,2355,2747]
    write('summary.csv',rows[:7]);write('sweep.csv',rows)
    print('PASS',len(rows),'runs')
    print((out/'summary.csv').read_text())

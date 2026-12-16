"""Run from OpenNPU-VP after building verification/cycles and the original pareto suite."""
import csv, subprocess, concurrent.futures as cf
from pathlib import Path
from collections import defaultdict

out=Path('results/cycles/tmr')
out.mkdir(exist_ok=True)
def read(name):
    with open(name,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def write(name,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def sim(h,wait,idx=6,fault=0):
    log=subprocess.check_output(['build/cycles/sim',str(idx),'4','2','4','-',str(h),str(wait),str(fault)],
                                stderr=subprocess.STDOUT,text=True)
    rec={l.split()[0]:l.split()[1:] for l in log.splitlines() if l}
    ticks,first,last,*_,busy,right=map(int,rec['RESULT'])
    assert busy==296+136*wait
    assert ticks==[106920,277258,314616][[6,2,5].index(idx)]+360*136*wait
    return ticks,right,int(rec.get('CHECKSUM',['0'])[0])

def check(r):
    h,b,row,col=map(int,[r['protected_bits'],r['bit'],r['row'],r['col']])
    f=1+((row*10+col)*16+b)*2+int(r['type'][-1])
    n,right,checksum=sim(h,0,6,f)
    assert (right,checksum)==(int(r['correct']),int(r['checksum'])),(r,right,checksum)
    if h and row==7 and col==9:
        assert sim(h,1,6,f)[1:]==(right,checksum)
    return dict(H=h,fault=f,cycles=n,correct=right,checksum=checksum)

if __name__=='__main__':
    sites=read('results/pareto/sites.csv')
    assert len(sites)==43520
    with cf.ThreadPoolExecutor(8) as pool:
        rows=[]
        for r in pool.map(check,sites):
            rows.append(r)
            if len(rows)%2560==0: print('verified',len(rows),flush=True)
    write('replay.csv',rows)

"""Recombine two independent single-site test sets; no simultaneous faults."""
from pathlib import Path
import csv
remote=Path('results/cycles').is_dir()
root=Path('results/pair' if remote else 'results')
def read(p):
    with Path(p).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
def screen():
    raw=read('results/cycles/tmr/replay.csv' if remote else '../cycles/results/tmr/replay.csv')
    old=read('results/pipeline/pipe/faults.csv' if remote else '../pipeline/results/pipe/faults.csv')
    safe=read('results/pipeline/safe/faults.csv' if remote else '../pipeline/results/safe/faults.csv')
    raw.sort(key=lambda r:int(r["fault"]))
    a=[[int(r['correct']) for r in raw if int(r['H'])==h] for h in range(17)]
    assert all(len(z)==2560 for z in a)
    assert len(old)==len(safe)==5120 and all(int(r['fault'])==i+1 for i,r in enumerate(old))
    assert a[8]==[int(r['correct']) for r in old[:2560]]
    p=[[344 if (i//2)%16>=16-n else int(r['correct']) for i,r in enumerate(old[2560:])] for n in range(17)]
    assert p[9]==[int(r['correct']) for r in safe[2560:]]
    grid=[]
    for h,ac in enumerate(a):
        for n,pr in enumerate(p):
            minimum=min(min(ac),min(pr))
            grid.append(dict(A=h,P=n,acc_min=min(ac),prod_min=min(pr),minimum=minimum,
                correct=sum(ac)+sum(pr),mean_pct=(sum(ac)+sum(pr))/18432,worst_pct=minimum/3.6,
                meets_accuracy=int(minimum>=342)))
    write('accuracy.csv',grid)
    selected=sorted((r for r in grid if r['meets_accuracy']),key=lambda r:r['A']+r['P'])
    with (root/'pairs.txt').open('w') as f:
        for r in selected:print(r['A'],r['P'],file=f)
    print(len(grid),len(selected),min(r['A']+r['P'] for r in selected))
if __name__=='__main__':screen()

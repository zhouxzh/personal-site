"""Recompute each front from integer counts. Run after tmr.py."""
from tmr import read,write,sim,defaultdict,out

def objectives(row,worst):
    return (-row['correct'], -row['minimum'] if worst else 0, row['extra_FF'],
            row['extra_LUT6'], row['cycles'], -row['images_s'])

def mark(rows,worst):
    key='joint_front' if worst else 'mean_front'
    for r in rows:
        a=objectives(r,worst)
        r[key]=int(not any(b!=a and all(i<=j for i,j in zip(b,a))
                           for b in (objectives(s,worst) for s in rows)))
    print(key,[r['H'] for r in rows if r[key]])

def main():
    hw=read('results/pareto/resources.csv')
    old=read('results/pareto/summary.csv')
    replay=defaultdict(dict)
    for r in read(out/'replay.csv'):
        assert int(r['cycles'])==106920
        replay[int(r['H'])][int(r['fault'])]=int(r['correct'])
    results=[]
    for policy in ('parallel','hold'):
        rows=[]
        for h in range(17):
            wait=int(policy=='hold' and h>0)
            counts=replay[h]
            assert set(counts)==set(range(1,2561))
            total,minimum=sum(counts.values()),min(counts.values())
            assert int(old[h]['protected_bits'])==int(hw[h]['protected_bits'])==h
            assert total==int(old[h]['correct']) and abs(minimum/3.6-float(old[h]['worst_pct']))<1e-6
            ff,lut=int(hw[h]['extra_FF']),int(hw[h]['array_LUT6'])-int(hw[0]['array_LUT6'])
            assert ff==160*h and lut==80*h
            n,arm,rv=[sim(h,wait,i)[0] for i in (6,2,5)]
            rows.append(dict(policy=policy,H=h,correct=total,minimum=minimum,
                mean_pct=round(total/9216,8),worst_pct=round(minimum/3.6,8),
                extra_FF=ff,extra_LUT6=lut,cycles=n//360,us=n/36000,images_s=round(36e9/n,3),
                arm_cycles=arm,arm_us=round(arm/36000,6),arm_images_s=round(36e9/arm,3),
                rv64_cycles=rv,rv64_us=round(rv/36000,6),rv64_images_s=round(36e9/rv,3)))
        mark(rows,False)
        mark(rows,True)
        assert [r['H'] for r in rows if r['joint_front']]==[*range(10),16]
        results.extend(rows)
    write('joint.csv',results)

if __name__=='__main__':
    main()

import argparse,csv,struct,hashlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--compare',action='store_true')
args=p.parse_args()
base=Path(__file__).resolve().parent
gold=[list(map(int,r)) for r in list(csv.reader((base/'gold.csv').open()))[1:]]
def check(ok,*msg):
    if not ok:raise ValueError(msg)
check(len(gold)==360,'dataset')
ref=b''.join(struct.pack('<16i',*r[2:],*([0]*6)) for r in gold)
correct=sum(max(range(10),key=r[2:].__getitem__)==r[1] for r in gold)
def read(path):
    log=path.with_suffix('.log').read_text()
    check('GUARDS OK' in log and 'DONE' in log and 'ERROR' not in log,path)
    res,lt=([list(map(int,l.split(',')[1:])) for l in log.splitlines() if l.startswith(prefix)] for prefix in ('RES,','LT,'))
    raw=path.with_suffix('.bin').read_bytes()
    check(raw==ref*2,path,'scores')
    check(res==[[ws,0,correct,1048214491,0,0,0,368640] for ws in (0,1)],path,'classification')
    return raw,res,lt
table=[]
for batch in (1,4,8,16):
 for mode in (0,1):
    d=base/'perf'/f'{batch}-{mode}'
    raw,res,lt=read(d/'vp')
    if args.compare:check((raw,res,lt)==read(d/'qbox'),d,'platform mismatch')
    expected=[]
    for ws in (0,1):
        hidden=pairs=0
        for b in range((360+batch-1)//batch+1):
            n=min(batch*b,360)
            if b and mode:
                m=n-(b-1)*batch
                hidden+=3*min(8+4*m,30+m+ws*(16+2*m))
                pairs+=3
            dma=96+48*b+12*n
            spad=64+8*n+64*b
            arr=4*(n+(30+16*ws)*b)
            acc=(4+6*ws)*n
            ram=2*(64+6*n)
            total=dma+spad+arr+acc+ram-hidden
            expected.append([ws,n,dma,spad,arr,acc,total,hidden,pairs])
            if b==1:first=total
        us=total/200
        table.append([batch,mode,['OS','WS'][ws],correct,first/200,total,us,round(us/360,6),round(360e6/us),hidden,pairs])
    check(expected==lt,d,'timing')
    print(d.name,'PASS',len(lt),'records',hashlib.sha256(raw).hexdigest())
with (base/'performance.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow('batch overlap flow correct first_batch_us cycles total_us mean_us img_s hidden pairs'.split())
    w.writerows(table)

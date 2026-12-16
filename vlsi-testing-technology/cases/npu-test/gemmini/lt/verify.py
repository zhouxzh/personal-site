"""Offline comparison only. No simulator is launched here."""
from pathlib import Path
import csv, gzip, struct, sys
base = Path(__file__).resolve().parent
ref = base.parent/"gemmini-lab/fi"
if not ref.is_dir(): ref=base.parent
res = base/'results'
def check(ok, *info):
    if not ok:
        raise ValueError(info)
records = []
for arch in ('arm','rv64'):
    log = (res/f'{arch}.log').read_text()
    check('GUARDS OK' in log and 'DONE' in log and 'ERROR' not in log,arch)
    data = [list(map(int,line.split(',')[1:])) for line in log.splitlines() if line.startswith('RES,')]
    trace = (res/f'{arch}.bin').read_bytes()
    size = 360*16*4
    check(len(data)==130 and len(trace)==size*130,arch,len(data),len(trace))
    if arch=='arm':
        baseline = trace,data
    else:
        check(baseline==(trace,data),'CPU mismatch')
    for idx,(ws,f,correct,h,errors,reads,changes,macs) in enumerate(data):
        check((ws,f)==divmod(idx,65) and errors==0 and macs==368640,arch,idx)
        flow=['os','ws'][ws]
        if not f:
            check((correct,h,reads,changes)==(344,1048214491,0,0),flow)
        else:
            check(reads==(920 if ws else 720),flow,f)
        records.append((arch,flow,f,(f-1)//2 if f else '',(f-1)%2 if f else '',correct,h,reads,changes,macs))
    print(arch,'PASS 130 cases, 7200 clean scores, guards and padding')
with (res/'summary.csv').open('w') as fp:
    w=csv.writer(fp)
    w.writerow('cpu flow fault bit sa correct checksum opportunities activated macs'.split())
    w.writerows(records)
if '--reference' in sys.argv:
    scan={(r['flow'],int(r['id'])):r for r in csv.DictReader((ref/'scan.csv').open())}
    for idx,(_,flow,f,bit,sa,correct,h,reads,changes,_) in enumerate(records[:130]):
        key=flow,64+f if f else 0
        if f:
            r=scan[key]
            check([int(r[k]) for k in 'correct checksum opportunities activated'.split()]==[correct,h,reads,changes],key,r)
        with gzip.open(ref/'logs'/('%s-%03d.gz'%key),'rt') as fp:
            rows=[line.split()[2:] for line in fp if line.startswith('ACC ')]
        check(len(rows)==360,key)
        for i,row in enumerate(rows):
            exp=struct.pack('<16I',*(int(v,16) for v in row))
            off=idx*size+i*64
            check(trace[off:off+64]==exp,key,i)
    print('PASS offline reference: 130 cases x 360 images x 16 int32, both CPUs identical')


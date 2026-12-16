from pathlib import Path
import csv, sys
base=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok: raise ValueError(msg)
table=[]
for batch,folder in [(1,'single'),(16,'results')]:
    for arch in ('arm','rv64'):
        path=base/folder/arch
        log=path.with_suffix('.log').read_text()
        require('DONE' in log and 'GUARDS OK' in log and 'ERROR' not in log,path)
        entries=[list(map(int,s.split(',')[1:])) for s in log.splitlines() if s.startswith('LT,')]
        expected=[]
        for ws in (0,1):
            counts=[96,64,0,0]
            expected.append([ws,0,*counts])
            for i in range(0,360,batch):
                m=min(batch,360-i)
                # DMA: bias, 4 A tiles, output. Scratchpad: load A, read A and B.
                costs=[6*8+12*m,8*m+64,4*(m+30+16*ws),(4+6*ws)*m]
                counts=[x+y for x,y in zip(counts,costs)]
                expected.append([ws,i+m,*counts])
            require(entries[len(expected)-1]==expected[-1],path)
            us=sum(counts)*0.005
            first=sum(entries[len(expected)-(360+batch-1)//batch][2:])*0.005
            table.append([batch,arch,'WS' if ws else 'OS',*counts,sum(counts),round(first,4),round(us,4),round(us/360,6),round(360e6/us,2)])
        require(entries==expected,path)
        if batch==1 and "--counts-only" not in sys.argv:
            raw=path.with_suffix('.bin').read_bytes()
            ref=(base/'results'/arch).with_suffix('.bin').read_bytes()
            size=360*16*4
            require(len(raw)==size*2 and raw==ref[:size]+ref[65*size:66*size],path)
for row in table: print(*row)
with (base/'timing.csv').open('w', newline='') as fp:
    w=csv.writer(fp)
    w.writerow('batch cpu flow dma spad array acc total_cycles cold_batch_us total_us mean_us images_per_s'.split())
    w.writerows(table)

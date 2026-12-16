from pathlib import Path
import csv,hashlib,re
base=Path(__file__).resolve().parent
data=(base/'../../build/cycles/vectors.h').read_bytes()
assert hashlib.sha256(data).hexdigest()=='e9c3aed773ff7d01a829f069e037a5e8c75166d837b913e119b07d923373f96b'
def get(k):return list(map(int,re.findall(r'-?\d+',data.decode().split(' '+k+'[')[1].split('=')[1].split(';')[0])))
x,w,b,y,l=map(get,['pixels','weights','bias','scores','labels'])
assert len(l)==360
with (base/'gold.csv').open('w',newline='') as f:
    wr=csv.writer(f,lineterminator='\n')
    wr.writerow(['i','label']+list(range(10)))
    for i in range(360):
        z=[b[j]+sum(x[i*64+k]*w[j*64+k] for k in range(64)) for j in range(10)]
        assert z==y[i*10:i*10+10]
        wr.writerow([i,l[i],*z])
with (base/'segments.csv').open('w',newline='') as f:
    wr=csv.writer(f,lineterminator='\n')
    wr.writerow(['i','bias3','k0_15','k16_31','k32_47','k48_63'])
    for i in range(360):
        wr.writerow([i,b[3],*[sum(x[i*64+k]*w[192+k] for k in range(r,r+16)) for r in range(0,64,16)]])

from pathlib import Path
import re
src=Path("build/cycles/vectors.h").read_text()
def values(key):
    section=src.split(' '+key+'[')[1].split('=')[1].split(';')[0]
    return list(map(int,re.findall(r'-?\d+',section)))
w,p,b,s=map(values,['weights','pixels','bias','scores'])
assert list(map(len,[w,p,b,s]))==[640,23040,10,3600]
ref=[]
for i in range(360):
    for n in range(8):
        for c in range(10):
            val=b[c]+sum(w[c*64+k]*p[64*i+k] for k in range((n+1)*8))
            if n==7: assert val==s[10*i+c]
            ref.append(val)
for name,data,mask in [('weight',w,255),('pixel',p,255),('bias',b,65535),('refsum',ref,65535)]:
    Path(f'build/pnr/{name}.hex').write_text(''.join(f'{v&mask:x}\n' for v in data))

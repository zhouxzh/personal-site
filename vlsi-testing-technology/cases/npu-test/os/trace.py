import re
from pathlib import Path
s=Path("build/cycles/vectors.h").read_text()
def vals(n):return list(map(int,re.findall(r'-?\d+',s.split(' '+n+'[')[1].split('=')[1].split(';')[0])))
p,w,b,y,l=map(vals,('pixels','weights','bias','scores','labels'))
i=19;print(l[i],y[i*10:i*10+10])
for v in ('clean','ws','os'):
 z=b[3];out=[];cnt=0
 for k in range(64):
  product=p[i*64+k]*w[3*64+k]
  if v=='os' or (v=='ws' and k%8==3):
   cnt+=int((product & 64)==0);product |=64
  z=(z+product+32768)%65536-32768
  if k%8==7:out.append(z)
 print(v,out,cnt)

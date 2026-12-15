from pathlib import Path
import numpy as np,re,csv
def data(tag):
    rows=[]
    for l in Path(tag,'data.log').read_text().splitlines():
        if l.startswith('d ') and len(l.split())==21:
            x=list(map(float,l.split()[1:]))
            rows.append([x[7]-x[1],x[6],x[2],x[5],x[8],-x[2]-x[5],100*abs(x[2]+x[5]+x[8])/max(abs(x[8]),abs(x[2]+x[5]),1e-45),x[9]/1e6,x[10],*x[11:]])
    return np.array(rows)
def bv(d):
    for a,b in zip(d,d[1:]):
        if 0<a[4]<1e-7<=b[4]:
            return a[0]+(b[0]-a[0])*np.log(1e-7/a[4])/np.log(b[4]/a[4])
def integral(tag):
    s=Path(tag,'atlas.out').read_text()
    v=0;out=[]
    for line in s.splitlines():
        if 'V( cathode ) =' in line:v=float(line.split('=')[1].split()[0])
        if 'electrons =' in line and 'max E-fld' in line:e=float(line.split('=')[1].split()[0])
        if 'holes     =' in line and 'max E-fld' in line:out.append([v,e,float(line.split('=')[1].split()[0])])
    return np.array(out)
if __name__=='__main__':
    import sys
    for tag in sys.argv[1:]:
        d=data(tag);x=d[-1]
        print(tag,len(d),round(x[0],1),'%.3g %.3g %.2f%% %.3f'%(x[4],x[5],x[6],x[7]),'BV',bv(d),'int',integral(tag)[-1:])

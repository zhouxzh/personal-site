from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image
from read import *
tags='dc check local orig norings s r fine dense ion ion2 av ct strict trace2 high'.split()
files=[Path(p) for p in ['README.md','leakage.csv','read.py','report.py','rerun.ps1','leakage.png','breakdown.png','mesh.png']]
for tag in tags:
    for p in Path(tag).rglob('*'):
        if not p.is_file():continue
        if p.suffix=='.str' and tag not in ['check','local','s','av','dense'] and p.name!='start.str':continue
        if p.suffix in ['.in','.csv','.log','.err','.out','.str','.png','.set']:files.append(p)
for p in files:
    if p.suffix=='.png':
        with Image.open(p) as im:im.verify()
for n in ['dc','check','local']:
    d=data(n)
    assert np.isfinite(d).all() and d[-1,0]==1200 and np.all(np.diff(d[:,0])>0)
    print(n,len(d),max(d[1:,6]),d[-1])
assert len(list(csv.reader(open('leakage.csv',encoding='utf-8-sig'))))==21
assert bv(data('s'))>1200 and bv(data('av'))>1200
with ZipFile('JBS1200.zip','w',ZIP_DEFLATED) as z:
    for p in files:z.write(p)
with ZipFile('JBS1200.zip') as z:print(len(z.namelist()),z.testzip(),sum(x.endswith('.png') for x in z.namelist()))

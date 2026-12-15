from pathlib import Path
import subprocess,concurrent.futures,sys
tag=sys.argv[1]
d=Path(tag)
out=d/'png'
out.mkdir(exist_ok=True)
tpl=Path(r'C:\sedatools\work\diodeex05_0.set').read_text()
def go(job):
    v,w=job
    src=f'v{v}.str' if v else 'zero.str'
    name=f'{v:04}_{w}'
    if not (d/src).exists() or (out/(name+'.png')).exists():return
    q={'field':'Electric Field','potential':'Potential','structure':'Net Doping','mesh':'Net Doping','rings':'Net Doping','impact':'Impact Gen Rate'}[w]
    z='2.25, 1' if w not in ['rings','mesh'] else '2.45, 5'
    s=tpl.replace('Net Doping',q).replace('scale 1, 1','scale '+z)
    s=s.replace('title main auto',f'title main "4H-SiC JBS  |  Field plate + JTE + 4 rings  |  {v} V"').replace('title sub auto',f'title sub "ATLAS 5.30.0.R   /   {tag}   /   {w}"')
    if w=='mesh':s=s.replace('show mesh off','show mesh on').replace('show contours on','show contours off').replace('show materials off','show materials on')
    if w=='field':s=s.replace('1 min auto','1 min 0').replace('1 max auto','1 max 2.5e6')
    (d/(name+'.set')).write_text(s)
    subprocess.run([r'C:\sedatools\exe\tonyplot.exe',src,'-set',name+'.set','-png','png/'+name+'.png'],cwd=d,creationflags=subprocess.CREATE_NO_WINDOW,timeout=75,check=True)
jobs=[(0,w) for w in ['structure','rings','mesh']]+[(v,w) for v in range(0,1201,200) for w in ['field','potential']]+[(1200,'impact')]
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(go,jobs))

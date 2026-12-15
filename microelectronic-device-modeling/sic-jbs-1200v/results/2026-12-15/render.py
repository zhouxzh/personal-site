from pathlib import Path
import subprocess as sp,concurrent.futures as cf,sys
root=Path(__file__).resolve().parent
folder=root/'png'
folder.mkdir(exist_ok=True)
base=Path(r'C:\sedatools\work\diodeex05_0.set').read_text()
def render(job):
    tag,v,what=job
    title={'structure':'Net doping','mesh':'Mesh','detail':'JBS junctions','field':'Electric field','potential':'Potential','impact':'Impact generation'}[what]
    s=base.replace('title main auto',f'title main "4H-SiC JBS   |   {tag[-1]} rings   |   {title}   |   {v} V"').replace('title sub auto',f'title sub "ATLAS 5.30.0.R    {tag}_{v}.str    /    diagnostic run"')
    if what in ['detail','mesh']:s=s.replace('scale 1, 1','scale 2.2, 4')
    if what=='mesh':s=s.replace('show mesh off','show mesh on').replace('show contours on','show contours off').replace('show materials off','show materials on')
    if what in ['field','potential']:
        s=s.replace('Net Doping','Electric Field' if what=='field' else 'Potential')
        if what=='field':s=s.replace('1 min auto','1 min 0').replace('1 max auto',f'1 max {int(1e6*(1+v/200))}')
    if what=='impact':s=s.replace('Net Doping','Impact Gen Rate')
    if what=='detail':what='zoom'
    name=f'{tag}_{v:04}_{what}'
    if (folder/(name+'.png')).exists():return
    (root/'run'/(name+'.set')).write_text(s)
    sp.run([r'C:\sedatools\exe\tonyplot.exe',f'{tag}_{v}.str','-set',name+'.set','-png',str(folder/(name+'.png'))],cwd=root/'run',creationflags=sp.CREATE_NO_WINDOW,timeout=90,check=True)
    assert (folder/(name+'.png')).is_file(),name
jobs=[(sys.argv[1]+n,0,w) for n in '04' for w in ['structure','detail','mesh']]+[(sys.argv[1]+n,v,w) for v in range(0,1401,200) for n in '04' for w in ['field','potential']]+[(sys.argv[1]+n,v,'impact') for n in '04' for v in range(200,1401,200)]
if '--extra' in sys.argv:jobs=[job for job in jobs if job[1]==0 or job[2]=='impact']
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(render,jobs))


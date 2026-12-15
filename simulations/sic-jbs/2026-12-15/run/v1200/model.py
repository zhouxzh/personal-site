from pathlib import Path
import subprocess,sys
def run(tag,dose=1,scale=2.3,bh=1.2,mode='dc',model='aniso sic4h0001 e.side jny.min=1e-10 jpy.min=1e-10',inc='incomplete',base=4e15,temp=300):
    d=Path(tag);d.mkdir()
    s=[f'mesh space.mult={scale}']
    a=s.append
    x={0:.15,0.8:.09,1:.1,1.25:.1,2:.3,2.75:.1,3:.1,3.2:.1,4:.26,4.8:.1,5:.1,5.25:.1,7:.4,8.75:.09,9:.09,10:.25,12:.12,14:.65,22:1.3,29:.3,36:1,44:.3,63:.25,66:1.3,90:4}
    rings=[(46,49),(51,53.5),(56,58),(61,62.5)]
    for l,r in rings:x.update({l:.24,r:.24})
    for p,h in sorted(x.items()):a(f'x.mesh loc={p} spac={h}')
    for p,h in [(-.6,.25),(0,.04),(.25,.09),(.5,.06),(.7,.09),(1.2,.18),(3,.5),(10,1),(18,.35),(20,.6)]:a(f'y.mesh loc={p} spac={h}')
    a('region num=1 material=oxide y.max=0')
    a('region num=2 material=4H-SiC y.min=0')
    for l,r,name in [(0,.8,'anode'),(1.25,2.75,'pterm'),(3.2,4.8,'anode'),(5.25,8.75,'pterm')]:
        a(f'electrode name={name} x.min={l} x.max={r} y.min=-0.6 y.max=0')
    a('electrode name=pterm x.min=8.75 x.max=12 y.min=-0.6 y.max=-0.6')
    a('electrode name=cathode bottom')
    a(f'doping uniform region=2 n.type conc={base}')
    a('doping uniform region=2 n.type conc=1e18 y.min=18')
    for l,r in [(1,3),(5,9)]:a(f'doping gauss region=2 p.type conc=1e19 peak=0 char=0.21 ratio.lat=0.6 x.min={l+.36} x.max={r-.36}')
    if dose:
        for l,r,c in [(8,29,1.65),(29,44,0.92),(44,63,0.38)]+[(l,r,.35) for l,r in rings]:
            a(f'doping uniform region=2 p.type conc={dose*c*1e17:.5g} x.min={l} x.max={r} y.max=0.5')
    a('material material=4H-SiC affinity=3.6 eg300=3.25 taun0=1e-7 taup0=1e-7 arichn=146')
    a(f'contact name=anode workfunc={3.6+bh:.4f} surf.rec barrier')
    a('contact name=pterm common=anode')
    a(f'models srh fermi fldmob {inc} conmob temp={temp}')
    a('impact '+model)
    a('output e.field impact')
    a('method newton trap maxtrap=6 clim.dd=1e7 itlimit=18 ir.tol=1e-18 dvmax=30')
    a('probe name=peak field v.mag max y.min=0.001 y.max=18 x.min=0 x.max=89')
    a('probe name=gen generation max y.min=0.001 y.max=18 x.min=0 x.max=89')
    for j,p in enumerate([7,16,36,47.5,52.25,57,61.75]):a(f'probe name=p{j} potential x={p} y=0.2')
    for j,p in enumerate([0,4]):a(f'probe name=f{j} field v.mag x={p} y=0.01')
    a('solve init')
    a('save outf=zero.str')
    a('log outf=data.log')
    if mode=='dc':
        a('solve prev')
        for v in [1,2,5,10,20,30,50,75,100]:a(f'solve vcathode={v}')
        for v in range(200,1201,100):
            a(f'solve name=cathode vstep=50 vfinal={v} compl=1e-7 cname=cathode')
            if v%200==0:a(f'save outf=v{v}.str')
    else:
        a('curvetrace contr.name=cathode step.init=1 nextst.ratio=1.6 maxdv1=50 maxdv2=8 mincur=1e-11 controlres=1e9 curr.cont end.val=2e-7')
        a('solve curvetrace')
        a('save outf=last.str')
    a('quit')
    (d/'jbs.in').write_text('\n'.join(s)+'\n')
    p=subprocess.Popen([r'C:\sedatools\exe\atlas.exe','-P','1','jbs.in'],cwd=d,stdout=(d/'atlas.out').open('w'),stderr=(d/'atlas.err').open('w'),creationflags=subprocess.CREATE_NO_WINDOW)
    print(tag,p.pid)
if __name__=='__main__':exec(sys.argv[1])

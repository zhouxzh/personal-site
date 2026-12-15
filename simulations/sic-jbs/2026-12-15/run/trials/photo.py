from pathlib import Path
for n in [0,4]:
    tag=f'P{n}'
    s=['mesh space.mult=2.0']
    a=s.append
    strips=[(2+4*i,4+4*i+(2 if i==4 else 0)) for i in range(5)]
    rings=[(23.5+3.5*i,25.5+3.5*i) for i in range(n)]
    xx={1:.35,40:1,60:3,90:4}
    for l,r in strips+rings:
        for x in (l,r):xx[x]=.1
        xx[(l+r)/2]=.32
        xx[l-.75]=.25
    for l,r in strips: xx.update({max(1,l-1.8):.1,l-.2:.1,l+.25:.1,r-.25:.1})
    xx[22.75]=.2
    for x,h in sorted(xx.items()):a(f'x.mesh loc={x} spac={h}')
    for y,h in [(-.5,.2),(0,.06),(.6,.08),(1,.13),(3,.45),(9,.55),(12,.15),(15,.6)]:a(f'y.mesh loc={y} spac={h}')
    a('region num=1 material=oxide y.max=0')
    a('region num=2 material=4H-SiC y.min=0')
    for l,r in strips:
        a(f'electrode name=anode x.min={max(1,l-1.8)} x.max={l-0.2} y.min=-0.5 y.max=0')
        a(f'electrode name=pterm x.min={l+0.25} x.max={r-0.25} y.min=-0.5 y.max=0')
    a('electrode name=cathode bottom')
    a('doping uniform region=2 n.type conc=8e15')
    a('doping uniform region=2 n.type conc=1e19 y.min=12')
    for l,r in strips+rings:a(f'doping gauss region=2 p.type conc=1e19 peak=0 char=0.2247 ratio.lat=0.6 x.min={l+0.36} x.max={r-0.36}')
    a('material material=4H-SiC affinity=3.6 eg300=3.25 taun0=1e-7 taup0=1e-7')
    a('material material=4H-SiC real.index=2.6 imag.index=0.001')
    a('beam num=1 x.origin=40 y.origin=-2 angle=90 wavelength=0.35')
    a('contact name=anode workfunc=4.8')
    a('contact name=pterm common=anode short')
    a('models srh fermi fldmob incomplete conmob temp=300')
    a('impact aniso sic4h0001 ')
    a('output e.field impact')
    a('method newton trap maxtrap=5 climit=1e-4 itlimit=25 dvmax=2.5 ir.tol=1e-18')
    a('probe name=peak field v.mag max y.min=0.001 y.max=12 x.min=1 x.max=89')
    a('probe name=gen generation max y.min=0.01 y.max=11 x.min=1 x.max=65')
    for i,(l,r) in enumerate([(20,22)]+rings):a(f'probe name=pot{i} potential x={(l+r)/2} y=0.1')
    for i in range(5):
        x=22+3.5*i
        a(f'probe name=edge{i} field v.mag max x.min={x-1.5} x.max={x+1.5} y.min=0.001 y.max=1.5')
    a('solve init')
    a(f'save outf={tag}_0.str')
    a(f'log outf={tag}.log')
    a('solve b1=1e-7')
    a('solve name=cathode vcathode=1 vstep=1 vfinal=10')
    a('solve vcathode=20')
    a('solve vcathode=40')
    for v in range(200,1401,200):
        a(f'solve name=cathode vstep=40 vfinal={v} compl=1e-7 cname=cathode')
        a(f'save outf={tag}_{v}.str')
    a('quit')
    Path('run',tag+'.in').write_text('\n'.join(s)+'\n')



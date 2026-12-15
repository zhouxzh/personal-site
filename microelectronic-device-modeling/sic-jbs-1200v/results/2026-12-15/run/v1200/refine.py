from pathlib import Path
import subprocess,sys,shutil
def start(tag,base='dc',seed='0',kind='ct',tol='1e7',threshold='1e-10',model='aniso sic4h0001 e.side'):
    d=Path(tag);d.mkdir()
    src=Path(base)
    shutil.copy(src/'v1200.str',d/'start.str')
    s=(src/'jbs.in').read_text()
    s='mesh infile=start.str\n'+s[s.index('material material='):s.index('solve init')]
    s=s.replace('aniso sic4h0001 e.side',model).replace('jny.min=0 jpy.min=0',f'jny.min={seed} jpy.min={seed}').replace('climit=1e-4','clim.dd='+tol)
    s+='load infile=start.str master\nlog outf=data.log\nsolve prev\n'
    if kind=='ct':
        s+=f'curvetrace contr.name=cathode beg.val=1200 step.init=5 nextst.ratio=1.38 maxdv1=25 maxdv2=2 mincur={threshold} controlres=1e9 curr.cont end.val=2e-7\nsolve curvetrace\n'
    else:
        s+='solve name=cathode vstep=20 vfinal=1800 ionizint ionlines=200 lratio=1 deltav=10 ionstop ion.crit=1.1\n'
    s+='save outf=last.str\nquit\n'
    (d/'jbs.in').write_text(s)
    print(tag,subprocess.Popen([r'C:\sedatools\exe\atlas.exe','-P','1','jbs.in'],cwd=d,stdout=(d/'atlas.out').open('w'),stderr=(d/'atlas.err').open('w'),creationflags=subprocess.CREATE_NO_WINDOW).pid)
if __name__=='__main__':exec(sys.argv[1])


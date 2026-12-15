from pathlib import Path
import subprocess
for n in ('s','av'):
    f=Path(n)
    v=float([s for s in (f/'data.log').read_text().splitlines() if s.startswith('d ')][-1].split()[8])
    for prop in ['field','impact']:
        st=Path('check',f'1200_{prop}.set').read_text().replace('1200 V',f'{v:.1f} V').replace('check   /',n+'   /').replace('1 max 2.5e6','1 max 4e6')
        (f/(prop+'.set')).write_text(st)
        subprocess.Popen([r'C:\sedatools\exe\tonyplot.exe','last.str','-set',prop+'.set','-png',prop+'.png'],cwd=f,creationflags=subprocess.CREATE_NO_WINDOW)

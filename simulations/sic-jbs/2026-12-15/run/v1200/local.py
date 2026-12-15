from pathlib import Path
import subprocess
d=Path('local');d.mkdir()
s=Path('check/jbs.in').read_text()
for x,h in [('8.75','0.04'),('9','0.04'),('10','0.14'),('12','0.07'),('18','0.1')]:
    import re
    s=re.sub('x.mesh loc='+x+' spac=.*',f'x.mesh loc={x} spac={h}',s)
s=s.replace('y.mesh loc=0.5 spac=0.06','y.mesh loc=0.5 spac=0.03\ny.mesh loc=0.6 spac=0.03').replace('y.mesh loc=0.7 spac=0.09','y.mesh loc=0.7 spac=0.045')
(d/'jbs.in').write_text(s)
print(subprocess.Popen([r'C:\sedatools\exe\atlas.exe','-P','1','jbs.in'],cwd=d,stdout=(d/'atlas.out').open('w'),stderr=(d/'atlas.err').open('w'),creationflags=subprocess.CREATE_NO_WINDOW).pid)

import subprocess,os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
out=root/'cross'
out.mkdir(exist_ok=True)
import concurrent.futures as cf
def check(task):
        mode,idx=task
        elf=out/f'digits_{mode}'
        cmd=['stdbuf','-oL','-eL',str(root/'fi-sim'),'+permissive','+dramsim','+dramsim_ini_dir='+os.environ['C']+'/generators/testchipip/src/main/resources/dramsim2_ini','+max-cycles=1500000',f'+fi={idx}','+loadmem='+str(elf),'+permissive-off',str(elf)]
        proc=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=640,check=True)
        (out/f'{mode}-{idx}.raw').write_bytes(proc.stdout)
        lines=[l for l in proc.stdout.decode().splitlines() if l.startswith(('RESULT Digits','DIFF ','MEMSTAT','PESTAT'))]
        assert any('RESULT Digits ' in l for l in lines)
        (out/f'{mode}-{idx}.txt').write_text('\n'.join(lines)+'\n')
        print(lines,flush=True)
with cf.ThreadPoolExecutor(4) as pool:
    list(pool.map(check,[(m,idx) for m in ['ws','os'] for idx in [32,96]]))

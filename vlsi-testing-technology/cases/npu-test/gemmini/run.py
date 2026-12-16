import os,subprocess,time,gzip,sys,concurrent.futures as cf
from pathlib import Path
root=Path(__file__).resolve().parent
dest=root/'logs'
dest.mkdir(exist_ok=True)
cfg=Path(os.environ['C'])/'generators/testchipip/src/main/resources/dramsim2_ini'
def run(item):
    mode,idx=item
    path=dest/f'{mode}-{idx:03}.gz'
    if path.exists():return
    b=root/'bin'/('digits_'+mode)
    t=time.monotonic()
    proc=subprocess.run([str(root/'fi-sim'),'+permissive','+dramsim','+dramsim_ini_dir='+str(cfg),'+max-cycles=600000',f'+fi={idx}','+loadmem='+str(b),'+permissive-off',str(b)],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=500)
    data=proc.stdout
    print(mode,idx,round(time.monotonic()-t,1),proc.returncode,data.count(b'ACC '),flush=True)
    if proc.returncode or b'$finish' not in data or data.count(b'ACC ')!=360 or b'PESTAT ' not in data:
        path.with_suffix('.fail').write_bytes(data)
        raise ValueError(item)
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(data,mtime=0))
    tmp.replace(path)
indices=list(map(int,sys.argv[1:])) or [0]+[1+bank+bit*2+sa for bit in range(32) for bank in [0,64] for sa in [0,1]]
with cf.ThreadPoolExecutor(int(os.getenv('JOBS','9'))) as pool:
    list(pool.map(run,[(mode,i) for i in indices for mode in ['ws','os']]))

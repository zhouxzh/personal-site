from pathlib import Path
import json
with Path('results/os/nets.csv').open('w') as f:
    print('arch,A,P,distinct_Q',file=f)
    for v in ['ws','os']:
        for a,p in [(0,0),(8,9),(10,11)]:
            j=json.loads(Path(f'build/os/{v}-{a}-{p}/net.json').read_text())
            cells=next(m['cells'] for m in j['modules'].values() if len(m['cells'])>500)
            ff=[val for key,val in cells.items() if '.pe.' in key and '.bits[' in key and key.endswith('].ff')]
            q={x['connections']['Q'][0] for x in ff if x['type']=='TRELLIS_FF'}
            assert len(ff)==len(q)==80*(32+2*(a+p))
            print(v,a,p,len(q),sep=',',file=f)

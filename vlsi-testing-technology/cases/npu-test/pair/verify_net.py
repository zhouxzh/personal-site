"""Run on zhong3 after sweep.sh and retain independent Q counts before archiving."""
from analyze import net,root,write
rows=[]
for line in (root/'pairs.txt').read_text().splitlines():
    a,p=map(int,line.split())
    q=net(a,p)
    rows.append(dict(A=a,P=p,independent_bank_outputs=q))
assert len(rows)==72
write('nets.csv',rows)
print('PASS',len(rows),'synthesized netlists')

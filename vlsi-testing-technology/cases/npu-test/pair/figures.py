"""Rebuild plots, interactive table and summary from grid.csv in the course checkout."""
from pathlib import Path
import csv,json,math
here=Path(__file__).resolve().parent
assets=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(name):
    with (here/'results'/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
rows=read('grid.csv')
def I(r,k):return int(r[k])
def F(r,k):return float(r[k])
ok=[r for r in rows if r['status']=='pass']
front=[r for r in ok if r['front']=='1']
winner=next(r for r in rows if r['pair']=='8+9')
fast=max(ok,key=lambda r:F(r,'images_s'))
navy,teal,orange,gray='#193e57','#00766c','#b44c1a','#526472'
def label(x,y,t,c=navy,z=20,a='middle'):
    return f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}" fill="{c}">{t}</text>'
def rect(x,y,w,h,col,rad=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{col}"/>'
def dot(x,y,c,r=5,fill=True):
    return f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width="2.5" fill="{c if fill else "white"}"/>'
def line(x,y,u,v,c='#d4dfdc',w=1):
    return f'<path d="M{x},{y} L{u},{v}" stroke="{c}" stroke-width="{w}"/>'
def save(name,title,s,height):
    (assets/('pair-'+name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="{height}" font-family="Microsoft YaHei,sans-serif"><title>{title}</title>\n'+s+'</svg>',encoding='utf8')
# Entire design space, no timing imputation for rejected pairs.
s=label(32,23,'A',navy,21)+label(345,23,'乘积保护位数 P',navy,21)
for i in range(17):
    s+=label(79+i*34,51,i,gray,17)+label(32,73+(16-i)*20,i,gray,16)
colors={'accuracy':'#e4e9ed','timing':'#edb18b','pass':'#88c8be','front':teal,'winner':orange}
for r in rows:
    x=63+I(r,'P')*34; y=58+(16-I(r,'A'))*20
    k='winner' if r==winner else 'front' if r['front']=='1' else r['status']
    s+=rect(x,y,31,18,colors[k])
    if k in ('winner','front'):s+=label(x+16,y+15,'★' if k=='winner' else '●','white',15)
bad=sum(r['status']=='timing' for r in rows)
s+=label(704,50,'每个格子是一种位宽组合',navy,23,'start')
for i,(k,txt) in enumerate([('accuracy','217 组准确率不足，未布线'),('timing',f'{bad} 组未过速度门槛'),('pass',f'{len(ok)} 组达标（含前沿）'),('front',f'其中 {len(front)} 组在综合前沿'),('winner','最低成本点  A = 8，P = 9')]):
    s+=rect(704,89+i*57,34,22,colors[k])+label(754,108+i*57,txt,navy,21,'start')
save('map','横轴乘积保护位数，纵轴累加器保护位数，星号为最低成本点',s,406)
# Both projections show the SAME dominance decisions. Horizontal coordinate is
# strictly monotone in FF and COMB. Avoid connecting distinct trade-offs.
s=''
for offset,k,title in [(0,'images_s','最慢一次的吞吐量（万张/秒）'),(574,'minimum','最差故障答对张数（共 360 张）')]:
    x=lambda r:offset+78+29.5*(I(r,'cost_bits')-17)
    ymax=math.ceil(F(fast,'images_s')/20000)*2
    if k=='images_s':
        y=lambda v:300-226*(v-30)/(ymax-30)
        ticks=range(30,ymax+1,2)
    else:
        y=lambda v:278-89*(v-342)
        ticks=[342,343,344]
    s+=label(offset+292,28,title,navy,22)
    for t in ticks:
        s+=line(offset+70,y(t),offset+536,y(t))+label(offset+59,y(t)+6,t,gray,17,'end')
    for n in [17,19,21,23,25,27,29,32]:
        s+=label(offset+78+29.5*(n-17),328,n,gray,18)
    s+=label(offset+294,359,'保护位数之和 A + P',navy,19)
    for r in sorted(ok,key=lambda r:2 if r==winner else int(r['front'])):
        col=orange if r==winner else teal if r['front']=='1' else '#8299a6'
        v=F(r,k)/(10000 if k=='images_s' else 1)
        s+=dot(x(r),y(v),col,7 if r==winner else 5,r['front']=='1')
s+=dot(208,53,orange)+label(225,59,'最低成本',orange,17,'start')+dot(380,53,teal)+label(395,59,'其他前沿点',teal,17,'start')
s+=dot(778,53,gray,5,False)+label(797,59,'达标但被支配（同坐标可重叠）',gray,17,'start')
save('front','两图都按平均准确率、最差准确率、资源和最低吞吐量判断支配',s,369)
# Sensitivity to fixed clock vs per-design operating point.
runs=read('runs.csv')
bundle=[]
for r in rows:
    hz=[round(F(t,'MHz'),7) for t in runs if t['A']==r['A'] and t['P']==r['P']]
    assert len(hz)==(0 if r['status']=='accuracy' else 3)
    bundle.append([I(r,'acc_min'),I(r,'prod_min'),F(r,'mean_pct'),hz,r['FF'],r['COMB'],r['status'],r['front'],r['dominated_by'],r['fixed100_front'],F(r,'images_s') if hz else None])
(assets/'pair-view.js').write_text((here/'view.js').read_text(encoding='utf8').replace('/*DATA*/null',json.dumps(bundle,separators=(',',':'))),encoding='utf8')

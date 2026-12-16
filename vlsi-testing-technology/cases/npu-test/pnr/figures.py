"""Build Marp figures and the per-seed explorer using archived STA reports."""
import csv,json
from pathlib import Path
here=Path(__file__).resolve().parent
assets=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(name):
    with (here/'results'/name).open() as f:
        return [{k:float(v) for k,v in row.items() if k not in ('source','sink')} for row in csv.DictReader(f)]
rows=read('pareto.csv')
runs=read('runs.csv')
teal,orange,navy,gray='#096b63','#b54a20','#234666','#526568'
def text(x,y,t,c=navy,size=20,a='middle'):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" fill="{c}">{t}</text>'
def line(x,y,u,v,c='#d4dfdc',w=1):
    return f'<path d="M{x},{y} L{u},{v}" stroke="{c}" stroke-width="{w}"/>'
def dot(x,y,c,r=6,solid=True):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c if solid else "white"}" stroke="{c}" stroke-width="2.4"/>'
def save(name,s,title):
    (assets/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="350" font-family="Microsoft YaHei,sans-serif"><title>{title}</title>\n{s}</svg>',encoding='utf8')

def axis(x0,width,ticks,label,step=1):
    x=lambda h: x0+width*h/16
    y=lambda v: 278-222*(v-ticks[0])/(ticks[-1]-ticks[0])
    s=text(x0,26,label,navy,22,'start')
    for v in ticks:
        s+=line(x0,y(v),x(16),y(v))+text(x0-12,y(v)+6,v,gray,18,'end')
    for h in range(0,17,step):
        s+=text(x(h),307,h,navy,18)
    s+=text(x(8),340,'高位保护数 H（位）',navy,20)
    return s,x,y
s,x,y=axis(78,1032,[60,70,80,90,100,110],'布局布线后的 Fmax（MHz）')
s+=line(555,8,555,31,navy,3)+dot(555,19,teal)+text(576,26,'范围与中位数',teal,20,'start')
for v,label in [(100,'原假设 100'),(89.1,'30 万张/秒需 89.1')]:
    s+=line(x(0),y(v),x(16),y(v),orange,1.8)
    s+=text(828 if v==100 else 1010,26,label,orange)
for h,r in enumerate(rows):
    for k in ('min_MHz','max_MHz'):
        s+=line(x(h)-8,y(r[k]),x(h)+8,y(r[k]),navy,2)
    s+=line(x(h),y(r['min_MHz']),x(h),y(r['max_MHz']),navy,3)+dot(x(h),y(r['median_MHz']),teal)
save('pnr-frequency',s,'同一器件同一约束，17 档各跑三次，圆点为中位数')
s=''
for offset,key,ticks,label,scale in [(0,'us',[2.5,3,3.5,4,4.5],'单张延迟（μs）',1),(574,'images_s',[20,24,28,32,36],'吞吐量（万张/秒）',1e4)]:
    a,x,y=axis(offset+70,466,ticks,label,2)
    s+=a
    prev=None
    for h,r in enumerate(rows):
        pt=x(h),y(r[key]/scale)
        if prev: s+=line(*prev,*pt,teal,3)
        prev=pt
    for h,r in enumerate(rows):
        s+=dot(x(h),y(r[key]/scale),teal,5,bool(r['median_MHz_front']))
save('pnr-speed',s,'297 拍，按各档 Fmax 中位数换算，实心为综合前沿')
payload=[]
for h,r in enumerate(rows):
    vals=[z for z in runs if z['H']==h]
    assert len(vals)==3
    payload.append([int(r['FF']),int(r['COMB']),r['mean_pct'],int(r['minimum']),int(r['seed']),int(r['median_MHz_front']),[[z['MHz'],z['period_ns'],z['route_ns']] for z in vals]])
(assets/'pnr-view.js').write_text((here/'view.js').read_text(encoding='utf8').replace('/*DATA*/null',json.dumps(payload)),encoding='utf8')
# H=8, median seed. Group the reported arcs by their path order.
mid=rows[8]
path=json.loads((here/'results/h8'/f"s{int(mid['seed'])}.json").read_text())['critical_paths'][0]['path']
assert path[1]['type']==path[3]['type']==path[-2]['type']=='routing'
times=[path[0]['delay'],path[1]['delay'],path[2]['delay'],path[3]['delay'],sum(z['delay'] for z in path[4:-2]),path[-2]['delay']]
assert abs(sum(times)-1000/mid['median_MHz'])<0.001
s=text(15,32,'起点  (63, 31)     →     乘法器  (63, 58)     →     加法进位链  (71, 24)     →     终点  (73, 23)',navy,23,'start')
x=22
for i,(t,name) in enumerate(zip(times,['寄存器输出','到乘法器','乘法','到加法器','进位链','到寄存器'])):
    w=1100*t/sum(times)
    col=teal if i%2==0 else orange
    s+=f'<rect x="{x}" y="135" width="{w}" height="50" fill="{col}"/>'
    center=min(1060,max(90,x+w/2))
    s+=line(x+w/2,135 if i%2==0 else 185,center,99 if i%2==0 else 220,col,2)
    s+=text(center,87 if i%2==0 else 248,f'{name} {t:.3f}',col,20)
    x+=w
s+=text(570,316,'逻辑及寄存器 5.697 ns     +     布线 6.736 ns     =     关键路径 12.433 ns',navy,24)
save('pnr-path',s,'H=8 种子 3 的寄存器间时序路径，长度按延迟占比绘制')
# Project the front onto protection width and throughput for the high-accuracy candidates.
s=text(70,27,'最差至少答对 343 张的方案 · 中位吞吐量（万张/秒）',navy,22,'start')
s+=dot(805,20,teal)+text(823,27,'综合前沿',teal,20,'start')+dot(970,20,gray,6,False)+text(988,27,'被支配',gray,20,'start')
x=lambda h:110+(h-9)*136
y=lambda speed:266-(speed-25.3)*124
for t in [25.5,26,26.5,27]:
    s+=line(85,y(t),1100,y(t))+text(70,y(t)+6,t,gray,18,'end')
for r in rows[9:]:
    h=int(r['H'])
    v=r['images_s']/10000
    front=bool(r['median_MHz_front'])
    c=teal if front else gray
    s+=dot(x(h),y(v),c,7,front)+text(x(h),y(v)-16,f'{v:.2f}',c,20)
    s+=text(x(h),294,f'H = {h}',c)+text(x(h),328,f"{int(r['FF'])} FF",gray,18)
save('pnr-front',s,'高 9 到 16 位中，9、11、15、16 位在综合前沿上')

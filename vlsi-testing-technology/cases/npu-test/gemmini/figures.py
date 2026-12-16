"""Regenerate teaching graphics and fault lookup from archived measurements."""
import csv,json
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(name):
    with (here/name).open() as f:return list(csv.DictReader(f))
teal='#006f64';rust='#b64819';ink='#18394b';light='#d4e0e2'
def start(h):
    global s
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 {h}" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
def save(name):
    (out/f'gemmini-{name}.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
def txt(x,y,t,size=21,c=ink,b=500,anchor='middle'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{b}" fill="{c}">{t}</text>')
def rect(x,y,w,h,c):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="7"/>')
def line(x,y,u,v,c,w=2):
    s.append(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-width="{w}"/>')
from html import escape
rows=read('scan.csv')
assert len(rows)==256
def path(pts,color,width=3,dash=''):
    points=' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    s.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
def arrow(x,y,u,v,c):
    line(x,y,u,v,c,3)
    for t in [-1,1]:
        line(u,v,u-10,v+t*6,c,3)
def box(x,y,w,h,title,body,c):
    rect(x,y,w,h,c)
    txt(x+w/2,y+36,title,23,'white',700)
    txt(x+w/2,y+70,body,19,'white')
start(324)
txt(8,26,'数据流不同，PE 里的 c1 会换工作',24,ink,700,'start')
box(8,55,193,95,'Rocket','发出矩阵指令',ink)
box(255,55,235,95,'16 × 16 阵列','第 3 行、第 3 列',teal)
box(545,55,292,95,'累加器 SRAM','存储体 0 · 通道 3',rust)
box(894,55,214,95,'DMA 读出','核对十个分数',ink)
for x,u in [(202,252),(492,542),(838,891)]:arrow(x,102,u,102,ink)
for x,w,c,a,b,d in [(5,538,teal,'注入点 ①    PE 寄存器 c1 的输出','WS 取低 8 位作权重，OS 使用本地部分和。','故障可能被截断，也可能进入后续乘加。'),(565,547,rust,'注入点 ②    SRAM 的 32 位读数据线','回读部分和、输出最终分数时都可能用到。','同一通道跨地址共享，可能波及多张图。')]:
    rect(x,177,w,141,'#edf6f4' if c==teal else '#fcf3eb')
    txt(x+21,213,a,23,c,700,'start')
    txt(x+21,256,b,21,ink,500,'start')
    txt(x+21,292,d,21,ink,500,'start')
save('flow')
start(304)
txt(8,26,'每个方块是一批图，最后一批只有 8 张',23,ink,700,'start')
for i,(c,l) in enumerate([(rust,'存储体 0 · 注入故障'),(teal,'存储体 1 · 正常')]):
    rect(664+241*i,7,20,20,c)
    txt(693+241*i,25,l,19,ink,600,'start')
for j,m in enumerate(['WS','OS']):
    y=84+j*122
    txt(8,y+27,m,26,ink,700,'start')
    for i in range(23):
        x=80+i*45
        if not j:txt(x+19,y-13,i,17,ink)
        rect(x,y,38,39,rust if j or not i%2 else teal)
        txt(x+19,y+27,'16' if i!=22 else '8',19,'white',700)
    txt(80,y+77,['12 批经过存储体 0，共 184 张。每张读 5 次，合计 920 次。','23 批都经过存储体 0，共 360 张。每张读 2 次，合计 720 次。'][j],22,ink,600,'start')
save('banks')
for site in ['c1','sram']:
    for metric in ['correct','flips']:
        start(359)
        unit='准确率（%）' if metric=='correct' else '分类变化（张）'
        txt(4,25,unit,21,ink,700,'start')
        for x,color,flow in [(446,teal,'WS'),(585,rust,'OS')]:
            path([(x,18),(x+44,18)],color,3,'7 4' if flow=='OS' else '')
            txt(x+55,26,flow,22,color,700,'start')
        txt(1113,25,'无故障 95.56%' if metric=='correct' else '每次比较 360 张图',20,ink,600,'end')
        for sa in [0,1]:
            x=52+sa*562
            txt(x+241,64,f'Stuck-at-{sa}  ·  固定为 {sa}',22,ink,700)
            for t in range(5):
                y=293-53*t
                line(x,y,x+480,y,light,1.2)
                txt(x-8,y+6,t*(25 if metric=='correct' else 90),17,ink,500,'end')
            if metric=='correct':path([(x,293-212*344/360),(x+480,293-212*344/360)],'#8b793d',1.5,'4 5')
            for b in [0,4,8,12,16,20,24,28,31]:
                xx=x+480*b/31
                txt(xx,316,b,17)
                line(xx,293,xx,298,ink,1)
            txt(x+242,349,'位号（31 为符号位）',19)
            for flow,color in [('ws',teal),('os',rust)]:
                pts=[(x+480*int(r['bit'])/31,293-212*int(r[metric])/360) for r in rows if r['site']==site and r['flow']==flow and int(r['sa'])==sa]
                assert len(pts)==32
                path(pts,color,3,'7 4' if flow=='os' else '')
                for u,v in pts:
                    s.append(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="{4 if flow=="ws" else 2.5}" fill="{color}"/>')
        save(site+'-'+metric)
payload=[[int(r[k]) for k in ['opportunities','activated','scores','flips','lost','fixed','correct','peak']] for r in sorted(rows,key=lambda r:(r['flow']=='os',int(r['id'])))]
(out/'gemmini-view.js').write_text((here/'lookup.js').read_text(encoding='utf-8-sig').replace('/*DATA*/',json.dumps(payload,separators=(',',':'))),encoding='utf8')

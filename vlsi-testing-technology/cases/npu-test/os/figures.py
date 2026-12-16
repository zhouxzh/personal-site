"""Regenerate teaching graphics and fault lookup from archived measurements."""
import csv,json
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(name):
    with (here/'results'/name).open() as f:return list(csv.DictReader(f))
teal='#006f64';rust='#b64819';ink='#18394b';light='#d4e0e2'
def start(h):
    global s
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 {h}" font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
def save(name):
    (out/f'os-{name}.svg').write_text('\n'.join(s+['</svg>']),encoding='utf8')
def txt(x,y,t,size=21,c=ink,b=500,anchor='middle'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{b}" fill="{c}">{t}</text>')
def rect(x,y,w,h,c):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="7"/>')
def line(x,y,u,v,c,w=2):
    s.append(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-width="{w}"/>')
start(334)
for i,(color,head,down,body,end) in enumerate([(teal,'WS   权重驻留','部分和','留住权重','逐行接力，8 行完成 8 项'),(rust,'OS   输出驻留','权重','留住部分和','逐项反馈，1 行完成 64 项')]):
    x=i*570
    rect(x,2,550,330,['#eff7f5','#fcf3eb'][i])
    txt(x+275,39,head,26,color,700)
    for j in range(2):
        cx=x+183+209*j
        txt(cx,74,down+' ↓',20,color)
        for r in range(2):
            y=90+r*110
            rect(cx-78,y,156,60,color)
            txt(cx,y+38,body,21,'white',700)
            if r==0:txt(cx,181,down+' ↓',20,color)
            if j==0:
                txt(x+55,y+36,'像素 →',19)
                txt(x+287,y+38,'→',30,ink,700)
    txt(x+275,307,end,22,color,700)
save('mapping')
start(330)
bits=read('bits.csv')
for i,bank in enumerate('AP'):
    ox=52+i*565
    txt(ox+238,26,['累加器 A','乘积寄存器 P'][i],23,ink,700)
    for tick in [0,100,200,300,342]:
        y=263-tick*.59
        line(ox,y,ox+465,y,'#946719' if tick==342 else light,1.6)
        txt(ox-8,y+6,tick,16,ink,500,'end')
    for b in range(16):txt(ox+31*b,286,b,17)
    for arch,col in [('ws',teal),('os',rust)]:
        pts=[(ox+31*int(r['bit']),round(263-int(r['worst'])*.59,2)) for r in bits if r['bank']==bank and r['arch']==arch]
        for a,b in zip(pts,pts[1:]):line(*a,*b,col,3)
        for x,y in pts:s.append(f'<circle cx="{x}" cy="{y}" r="{5 if arch=="ws" else 3}" fill="{col}"/>')
    txt(ox+233,317,'位号（0 为最低位）',19)
txt(95,25,'WS',20,teal,700);txt(153,25,'OS',20,rust,700)
txt(1016,25,'达标线 342 张',19,'#946719',700)
save('bits')
start(282)
perf=read('performance.csv')
for i,b in enumerate([1,2,4,8]):
    y=32+i*64
    txt(57,y+10,f'{b} 张',21,ink,700)
    for j,(arch,col) in enumerate([('ws',teal),('os',rust)]):
        v=next(float(r['images_s'])/10000 for r in perf if r['A']=='8' and r['batch']==str(b) and r['arch']==arch and r['clock']=='fixed')
        yy=y+26*j-16
        rect(120,yy,v*2.95,20,col)
        txt(132+v*2.95,yy+17,f'{arch.upper()}  {v:.2f}',19,col,700,'start')
txt(932,37,'90 MHz · 万张 / 秒',22,ink,700)
save('batch')
# Masked faults restore the clean score. Activation is measured before voting.
data=[]
for arch in ['ws','os']:
    rows=read(f'{arch}-0-0/sites.csv')
    data.append([[int(r[k]) for k in ('activated','score_changed','label_changed','lost','fixed')] for r in rows])
js=(here/'lookup.js').read_text(encoding='utf-8-sig')
(out/'os-view.js').write_text(js.replace('/*DATA*/',json.dumps(data,separators=(',',':'))),encoding='utf8')

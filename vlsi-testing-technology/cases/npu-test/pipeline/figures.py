"""Rebuild the Marp illustrations from archived STA and RTL data."""
from pathlib import Path
import csv,json
here=Path(__file__).resolve().parent
out=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(f):
    with (here/'results'/f).open() as src:return list(csv.DictReader(src))
navy,teal,rust,gray='#214860','#08756c','#b34b21','#526666'
def txt(x,y,t,col=navy,sz=22,align='middle'):
    return f'<text x="{x}" y="{y}" font-size="{sz}" fill="{col}" text-anchor="{align}">{t}</text>'
def rect(x,y,w,h,col):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{col}"/>'
def save(name,s,title,height=320):
    (out/('pipe-'+name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="{height}" font-family="Microsoft YaHei,sans-serif"><title>{title}</title>\n{s}</svg>',encoding='utf8')
s=''
for y,name,labels in [(69,'原阵列',['像素寄存器','乘法器','加法器','部分和寄存器']),
                      (214,'两级流水',['像素寄存器','乘法器','乘积寄存器','加法器','部分和寄存器'])]:
    s+=txt(0,y+9,name,navy,23,'start')
    for i,lab in enumerate(labels):
        x=136+i*(212 if len(labels)==5 else 282)
        z=rust if lab=='乘积寄存器' else teal if lab.endswith('器') and '寄存' in lab else navy
        if i:
            start=x-(212 if len(labels)==5 else 282)+163
            s+=rect(start,y-2,x-start-8,4,gray)+f'<path d="M{x-10},{y-8} l10,8 -10,8Z" fill="{gray}"/>'
        s+=rect(x,y-31,163,62,z)+txt(x+81,y+8,lab,'white',21)
s+=txt(630,128,'同一拍完成乘法和加法',navy)+txt(430,279,'第一级 · 存乘积',teal)+txt(855,279,'第二级 · 加上北侧部分和',teal)
save('stages',s,'从单拍乘加到两级流水，省略权重和表决支路',300)
s=txt(18,28,'沿对角线推进的前四组运算',navy,23,'start')
for i in range(5):s+=txt(277+i*182,77,f'第 {i+1} 拍')
for j,lab in enumerate(['乘法与存储','加法与写回']):
    s+=txt(18,134+76*j,lab,navy,23,'start')
    for i in range(5):
        x=193+i*182;y=94+j*76;n=i-j
        s+=rect(x,y,168,62,('#d8efeb' if j==0 else '#dce8f0') if n>=0 else '#eee')
        s+=txt(x+84,y+40,f'波前 {n}' if n>=0 else '等待',teal if not j else navy)
s+=txt(577,287,'第 2 拍，波前 0 在加法级，波前 1 已进入乘法级。',gray,23)
save('wave',s.replace('前四组','前五组'),'波前间隔一拍，每轮只多一拍',305)
runs=read('runs.csv')
summary=read('summary.csv')
names=['原阵列','乘积未保护','乘积高 9 位保护']
s=txt(12,25,'布线后关键路径（ns）',navy,22,'start')
for i,(name,row) in enumerate(zip(names,summary)):
    m=next(r for r in runs if r['variant']==row['variant'] and r['MHz']==row['median_MHz'])
    y=59+i*77
    s+=txt(0,y+33,name,navy,21,'start')
    x=193
    for key,col in [('logic_ns',teal),('route_ns',navy)]:
        t=float(m[key])
        s+=rect(x,y,t*66,50,col)+txt(x+33*t,y+33,f'{t:.3f}','white',21)
        x+=t*66
    s+=txt(x+12,y+33,f"{float(m['ns']):.3f}",navy,22,'start')
s+=txt(440,25,'绿色 · 逻辑与寄存器',teal,20)+txt(664,25,'蓝色 · 布线',navy,20)
s+='<path d="M853,42 V276" stroke="#d86a25" stroke-width="3" stroke-dasharray="7 6"/>'+txt(945,25,'100 MHz 限值 10 ns',rust,20)
save('delay',s,'取各档中位频率对应的关键路径，三次实现的目标均为 100 MHz',287)
bits=read('product-bits.csv')
pairs=[[int(r['minimum']),int(r['fault'])] for r in bits]
assert len(pairs)==32
(out/'pipe-fault.js').write_text((here/'view.js').read_text(encoding='utf8').replace('/*DATA*/null',json.dumps(pairs)),encoding='utf8')
s=txt(12,26,'按布线后频率估算的吞吐量（万张/秒）',navy,22,'start')
for j in range(0,41,5):
    x=198+21*j
    s+=rect(x,61,1,204,'#d5e0df')+txt(x,288,j,gray,18)
for i,(name,row) in enumerate(zip(names,summary)):
    y=72+i*70
    v=float(row['median_images_s'])/1e4
    s+=txt(0,y+29,name,navy,21,'start')+rect(198,y,21*v,42,[navy,rust,teal][i])+txt(210+21*v,y+29,f'{v:.2f}',navy,22,'start')
s+='<path d="M828,44 V265" stroke="#cc7027" stroke-width="3" stroke-dasharray="6 4"/>'+txt(828,28,'吞吐量门槛 30',rust,21)
save('rate',s,'各取三次中位数，未保护乘积的方案不满足扩展故障要求',300)

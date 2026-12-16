"""Rebuild the Marp data illustrations from the recorded edge counters."""
import csv,json
from pathlib import Path
here=Path(__file__).resolve().parent
assets=here.parents[3]/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
def read(name):
    with (here/'results'/name).open() as f:return list(csv.DictReader(f))
def bar(x,y,w,h,color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'
def text(x,y,s,c='#17393c',align='middle',font=22):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{font}" fill="{c}">{s}</text>'
def svg(name,desc,content,h=330):
    (assets/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="{h}" font-family="Microsoft YaHei,sans-serif"><title>{desc}</title>\n'+content+'</svg>',encoding='utf8')
teal,blue,orange='#0d766e','#365973','#b34a1d'
trace=read('arm-pack-edges.csv')
assert len(trace)==296
s=text(0,24,'图 67 的阵列活动记录',teal,'start')
s+=bar(452,7,32,18,blue)+text(495,24,'装入本轮权重',blue,'start')+bar(726,7,32,18,teal)+text(769,24,'乘加与传递',teal,'start')
for i in range(8):
    x=21+i*139
    s+=text(x+65,69,'第 '+str(i+1)+' 轮')
    s+=bar(x,83,70,36,blue)+bar(x+70,83,59.5,36,teal)
    s+=text(x+35,109,20,'white')+text(x+100,109,17,'white')
    s+=text(x+65,150,trace[37*(i+1)-1]['partial9'],orange)
s+=text(575,186,'橙色数字为每轮结束时数字 9 的部分和。每轮重新装入 80 个权重。')
for i,r in enumerate(trace):
    a=int(r['active_pe'])
    s+=bar(21+i*3.73,302-(a*11 if a else 5),3.73,(a*11 if a else 5),teal if a else blue)
s+=text(21,330,'活动拍 1',blue,'start',20)+text(1125,330,'活动拍 296',blue,'end',20)+text(560,330,'绿色柱高表示当拍参与乘加的处理单元数',teal,'middle',20)
svg('cycles-array','逐拍记录的八轮权重装载与乘加活动',s,342)
rows=read('summary.csv')
s=text(10,24,'整批吞吐量（张/秒）',teal,'start')+text(1140,24,'相对同一 CPU',teal,'end')
for i,j in enumerate([0,1,2,3,4,5]):
    r=rows[j]
    y=47+45*i+(11 if i>=3 else 0)
    f=float(r['images_per_second']);w=round(f/200)
    label=['ARM 独算','ARM + 原接口','ARM + 打包','RV64 独算','RV64 + 原接口','RV64 + 打包'][i]
    s+=text(8,y+23,label,align='start')+bar(203,y,w,28,[blue,orange,teal][j%3])+text(216+w,y+22,f'{f:,.0f}',align='start')
    s+=text(1132,y+23,'%.2f×'%float(r['speedup_same_cpu']),teal,'end')
svg('cycles-rate','两种 CPU 算分和调用 NPU 的整批吞吐量与加速比',s)
cases={}
for r in read('sweep.csv'):
    if r['mode']=='core' or r['ram_cycles']!='2' or r['bytes_per_tick']!='4':continue
    cases.setdefault(r['cpu'],{}).setdefault(r['mode'],{})[r['bus_cycles']]=int(r['cycles'])
template=(here/'interactive.js').read_text('utf8')
(assets/'cycle-sweep.js').write_text(template.replace('/*COUNTERS*/null',json.dumps(cases,sort_keys=True)),encoding='utf8')

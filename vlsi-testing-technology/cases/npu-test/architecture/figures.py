"""Generate two lecture figures from the kernel counters and the 8 by 10 schedule."""
from pathlib import Path
import csv
dest=next(p for p in Path(__file__).resolve().parents if (p/'website/content').is_dir())/'website/content/vlsi-testing-technology/src/presentation/assets/npu-tmr'
teal,orange,ink='#0d766e','#b34a1d','#16383d'
def txt(x,y,t,color=ink,align='middle',size=22):
    return f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" font-size="{size}">{t}</text>'
def bar(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def save(file,title):
    (dest/(file+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="330" font-family="Microsoft YaHei,sans-serif"><title>{title}</title>'+s+'</svg>',encoding='utf8')
active=[sum(t==r+c for r in range(8) for c in range(10)) for t in range(17)]
assert sum(active)==80
s=txt(10,25,'当拍执行乘加的 PE 数量',ink,'start')+txt(558,25,'第 7～9 拍均有 8 个 PE 工作',teal)
for t,count in enumerate(active):
    x=58+63*t
    s+=bar(x,81,44,184,'#edf3f1')+bar(x,265-23*count,44,23*count,orange if count==8 else teal)
    s+=txt(x+22,255-23*count,count)+txt(x+22,299,t)
s+=txt(1100,299,'节拍')
save('occupancy','8 行 10 列阵列每轮 17 个节拍的活跃单元数')
rows={(r['cpu'],r['mode']):r for r in csv.DictReader((Path(__file__).parent/'measurements.csv').open())}
s=txt(12,27,'整批驱动指令数',ink,'start')+bar(442,10,25,18,teal)+txt(480,27,'ARM',teal,'start')+bar(590,10,25,18,orange)+txt(627,27,'RV64',orange,'start')
for j,(title,mode) in enumerate([('逐个写入','batch'),('现场打包','pack'),('预先打包','prepacked')]):
    y=55+94*j
    s+=txt(18,y+43,title,ink,'start')
    for i,arch in enumerate(['arm','rv64']):
        n=int(rows[arch,mode]['insns'])
        w=round(n/200)
        s+=bar(166,y+i*35,w,26,[teal,orange][i])+txt(180+w,y+21+i*35,f'{n:,}',ink,'start')
save('traffic','两种 CPU 在三种数据布局下的动态指令数，起点为零，比例尺相同')

from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
plt.rcParams.update({'font.family':FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name(),'axes.unicode_minus':False,'font.size':11,'axes.spines.right':False,'axes.spines.top':False})
base=Path(__file__).resolve().parent/'run'
root=base/'check'
series={}
with (root/'sensitivity.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('case,Vr_V,peak_MV_cm,Gmax_cm-3_s-1,R1_main_V,R2_main_V,R3_main_V,R4_main_V,Ia_A_um,Ik_A_um,residual_A_um'.split(','))
    for n in ['C4','ref','fine','half','off','full','dd','ir','tol']:
        path=base/'C4.log' if n=='C4' else root/n/(n+'.log')
        series[n]={}
        for line in path.read_text().splitlines():
            if not line.startswith('d '):continue
            a=list(map(float,line.split()[1:]))
            v=a[3]-a[0]
            if v>200:continue
            d=[a[6]/1e6,a[7],*[p-a[8] for p in a[9:13]],a[2],a[5],a[2]+a[5]]
            series[n][v]=d
            w.writerow([n,v,*[f'{x:.10g}' for x in d]])
        v=max(series[n])
        print(n,v,[round(x,4) for x in series[n][v][:6]])
fig,axes=plt.subplots(1,3,figsize=(14.5,5.2))
fig.subplots_adjust(top=.68,bottom=.23,left=.065,right=.98,wspace=.3)
fig.text(.062,.88,'4H-SiC JBS   /   四个浮空环的数值稳定性检查',fontsize=19,weight='bold',color='#14344d')
fig.text(.062,.80,'ATLAS 5.30.0.R     |     300 K     |     各环中心静电势减去主结中心静电势（V）     |     环号由内向外',color='#47596a')
for ax,(bias,case,label,name) in zip(axes,[(20,'ref','改变接地端','阴极接地'),(40,'fine','加密网格','5814 个节点'),(200,'half','减小升压步长','20 V 步长')]):
    ax.axhline(0,color='#a5adb5',lw=1)
    for n,lab,col in [('C4','原算例','#155f93'),(case,name,'#c35822')]:
        values=series[n][bias][2:6]
        ax.plot(range(1,5),values,'o-',label=lab,c=col,lw=2)
    ax.set_title(f'{bias} V   /   {label}',loc='left',pad=12)
    ax.grid(axis='y',alpha=.2)
    ax.set_xticks(range(1,5),[f'环 {i}' for i in range(1,5)])
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.15),frameon=False,ncol=2,fontsize=10)
fig.text(.062,.03,'每栏只比较同一反向电压下的两次求解。纵轴量程不同，曲线仅用于检查求解稳定性。',color='#785426')
fig.savefig(root/'sensitivity.png',dpi=150)


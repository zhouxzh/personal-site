from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager,FontProperties
import sys
font=r'C:\Windows\Fonts\msyh.ttc'
fontManager.addfont(font)
plt.rcParams.update({'font.family':FontProperties(fname=font).get_name(),'axes.unicode_minus':False,'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
prefix=sys.argv[1]
data=[]
for n in [0,4]:
    tag=prefix+str(n)
    rows=[list(map(float,line.split()[1:])) for line in Path('run',tag+'.log').read_text().splitlines() if line.startswith('d ')]
    d=np.array(rows)
    v=d[:,3]-d[:,0]
    out=np.column_stack((v,d[:,2],d[:,5],d[:,2]+d[:,5],d[:,6]*1e-6,d[:,7],d[:,8:]))
    np.savetxt(tag+'.csv',out,delimiter=',',header='Vr_V,Ia_A_um,Ik_A_um,residual_A_um,peak_MV_cm,Gmax_cm-3_s-1,main_V'+(',ring1_V,ring2_V,ring3_V,ring4_V' if n else ''),comments='',fmt='%.10g')
    print(tag,len(v),out[np.isin(v,[200,600,1200,1400])][:,[0,4,-1]])
    data.append(out)
fig,axes=plt.subplots(2,2,figsize=(13,8.2))
fig.subplots_adjust(top=.85,wspace=.24,hspace=.42,bottom=.11,left=.08,right=.975)
fig.text(.08,.94,'4H-SiC JBS   /   无环与四环的反向偏压扫描',size=20,weight='bold',color='#152e46')
fig.text(.08,.89,'Silvaco ATLAS 5.30.0.R     •     300 K     •     二维截面     •     '+prefix+' 组诊断数据，未确认雪崩击穿',color='#5c6878')
a,b,c,e=axes.flat
for i,(d,col,name) in enumerate(zip(data,['#126399','#c4531d'],['无环','4 环'])):
    v=d[:,0]
    a.plot(v,d[:,4],color=col,label=name,lw=2)
    b.plot(v[1:],d[1:,2]*1e18,'.-',color=col,label=name,ms=5,lw=1)
    e.semilogy(v[1:],np.where(d[1:,5]>0,d[1:,5],np.nan),color=col,lw=1.6,label=name)
for i,col in enumerate(['#155781','#10877b','#b47c0e','#bc493d']):
    c.plot(v,d[:,7+i]-d[:,6],color=col,label=f'环 {i+1}',lw=1.8)
for ax,title in zip(axes.flat,['SiC 内部峰值电场  (MV/cm)','阴极电流  (1e-18 A/μm) · 含数值噪声','环中心相对主结的电势  (V)','峰值碰撞电离产生率  (1/(cm³·s))']):
    ax.set_title(title,loc='left',size=13,pad=9)
    ax.set_xlabel('反向电压  (V)')
    ax.grid(alpha=.19)
    ax.legend(frameon=False,ncol=2,fontsize=9)
    ax.set_xlim(0,max(10,v.max()))
fig.text(.08,.02,'电流未跨过判据。峰值场取自 SiC 内部探针，TonyPlot 全图还包含氧化层及界面。',color='#86521d')
fig.savefig('png/'+prefix+'_summary.png',dpi=180)


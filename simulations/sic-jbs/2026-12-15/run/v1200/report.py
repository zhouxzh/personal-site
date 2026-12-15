from read import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
plt.rcParams.update({'font.family':FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name(),'axes.unicode_minus':False,'font.size':11,'axes.spines.right':False,'axes.spines.top':False})
header='Vr_internal_V,Vc_external_V,Isch_A_um,Ip_A_um,Ik_A_um,leakage_anode_A_um,balance_error_pct,peak_MV_cm,peak_G_cm3_s,main_V,jte_V,edge_V,ring1_V,ring2_V,ring3_V,ring4_V,window1_V_cm,window2_V_cm'
tags=['dc','s','check','orig','norings','r','ion','dense','av','ct','trace2','fine','strict','local','high','ion2']
for n in tags:
    if not Path(n,'data.log').exists():continue
    d=data(n)
    np.savetxt(n+'/points.csv',d,delimiter=',',header=header,comments='',fmt='%.11g')
    ii=integral(n)
    if len(ii):np.savetxt(n+'/ionization.csv',ii,delimiter=',',header='voltage_V,electron,hole',comments='',fmt='%.10g')
def select(n):
    return {row[0]:row for row in data(n) if row[0]>0 and (row[0]<=100 or row[0]%100==0)}
a,b,c=select('dc'),select('check'),select('local')
with open('leakage.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['反向电压 V','基础网格阳极反向电流 fA/μm','基础网格阴极电流 fA/μm','基础网格守恒误差 %','加密网格阳极反向电流 fA/μm','加密网格阴极电流 fA/μm','加密网格守恒误差 %','两网格阳极差异 %','基础场峰 MV/cm','加密场峰 MV/cm','局部细化阳极反向电流 fA/μm','局部细化阴极电流 fA/μm','局部细化守恒误差 %','局部细化场峰 MV/cm'])
    for v in a.keys():
        if v not in b:continue
        x,y=a[v],b[v]
        w.writerow([int(v)]+[round(z,6) for z in [x[5]*1e15,x[4]*1e15,x[6],y[5]*1e15,y[4]*1e15,y[6],100*abs(x[5]/y[5]-1),x[7],y[7]]]+([round(z,6) for z in [c[v][5]*1e15,c[v][4]*1e15,c[v][6],c[v][7]]] if v in c else ['']*4))
def frame(title,sub):
    fig,axs=plt.subplots(1,2,figsize=(13,5.9))
    fig.subplots_adjust(left=.08,right=.975,top=.72,bottom=.21,wspace=.26)
    fig.text(.075,.885,title,fontsize=20,weight='bold',color='#12364c')
    fig.text(.075,.799,sub,color='#536773')
    for ax in axs:
        ax.grid(alpha=.22)
        ax.set_xlabel('器件反向电压 (V)')
    return fig,*axs
blue,amber,green='#16649a','#bf4f1c','#147966'
fig,x,y=frame('4H-SiC JBS   /   反向漏电与电流守恒','300 K    •    假设肖特基势垒 0.85 eV    •    未添加雪崩启动电流    •    二维截面按出平面 1 μm 归一')
for n,col,l in [('dc',blue,'2,231 节点'),('check',amber,'4,590 节点'),('local',green,'5,738 节点')]:
    d=data(n)[1:]
    x.plot(d[:,0],d[:,5]*1e15,'.-',label=l,color=col)
    y.plot(d[:,0],d[:,6],'.-',label=l,color=col)
for ax in [x,y]:
    ax.set_xlim(0,1200);ax.legend(frameon=False,loc='lower right' if ax==x else 'upper left');ax.set_ylim(bottom=0)
x.set_title('阳极总反向电流 (fA/μm)',loc='left')
y.set_title('两端电流相对不平衡 (%)',loc='left')
fig.text(.075,.055,'阳极电流包含肖特基窗口及欧姆接触。结果仅适用于本截面和假定参数，整片漏电需另计面积、周长和缺陷贡献。',color='#725025')
fig.savefig('leakage.png',dpi=160)
fig,x,y=frame('4H-SiC JBS   /   击穿判据交叉检查','左图为 CURVETRACE 内部偏压与阴极电流，右图为独立定压扫描的电离积分。两种判据需分别解读。')
for n,col,l in [('s',blue,'基础网格，有启动项'),('dense',amber,'加密网格，800 V 起追踪'),('ct',green,'无启动项，截至 1300 V')]:
    if not Path(n,'data.log').exists():continue
    d=data(n);d=d[(d[:,0]>0)&(d[:,0]<2500)&(d[:,4]>0)]
    if n=='ct':d=d[d[:,0]<=1300]
    x.semilogy(d[:,0],d[:,4],'.-',label=l,color=col,lw=1.5)
x.axhline(1e-7,color='#84305d',ls='--');x.set_ylim(1e-15,2e-6);x.set_xlim(0,2450)
x.set_title('阴极电流 (A/μm)   ·   虚线为 1e-7',loc='left')
for name,c,label in [('dc',blue,'基础网格'),('check',amber,'加密网格'),('ion',green,'基础网格续扫'),('ion2','#993966','加密网格续扫')]:
    if not Path(name,'atlas.out').exists():continue
    ii=integral(name)
    if len(ii):y.plot(ii[:,0],ii[:,1:].max(axis=1),'.-',color=c,label=label)
y.axhline(1,color='#84305d',ls='--')
y.set_title('电子与空穴电离积分较大值   ·   虚线为 1',loc='left')
for ax in [x,y]:
    ax.axvline(1200,color='#707070',ls=':')
    ax.legend(frameon=False,loc='upper left',bbox_to_anchor=(0,.81) if ax==x else (0,1),fontsize=9)
fig.text(.075,.055,'点线标出 1200 V。启动项仅用于跟踪雪崩分支，其击穿前电流不能作为漏电。曲线不一致时不据此确定器件额定值。',color='#725025')
fig.savefig('breakdown.png',dpi=160)
fig,x,y=frame('1200 V   /   终端分压与网格敏感性','固定场板与 JTE，四道浅 p 区的中心位于 x = 20、23.5、27.5、32 μm。静电势探针深度为 0.2 μm。')
for n,col,l in [('dc',blue,'2,231 节点'),('check',amber,'4,590 节点'),('local',green,'5,738 节点')]:
    d=data(n)
    if d[-1,0]==1200:x.plot([7,14,18,20,23.5,27.5,32],d[-1,9:16]-d[-1,9],'o-',color=col,label=l)
    y.plot(d[:,0],d[:,7],'.-',color=col,label=l)
x.set_xlabel('横向位置 (μm)')
x.set_title('相对主结的静电势 (V)',loc='left')
y.set_title('SiC 内部电场探针峰值 (MV/cm)',loc='left')
for ax in [x,y]:ax.legend(frameon=False,fontsize=10)
fig.text(.075,.055,'相对电势含内建电势差。峰值探针与沿电场线插值得到的局部电场取样位置不同。',color='#725025')
fig.savefig('mesh.png',dpi=160)




"""Run with the path to the companion artifact root as argument."""
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import sys
root=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':8.5,'legend.fontsize':7.4,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.axisbelow':True,'axes.labelpad':2,'xtick.major.size':0,'ytick.major.size':0})
blue,orange,green='#153F60','#A9431B','#007566'
def panels():
 f,axs=plt.subplots(1,2,figsize=(4.74,1.98))
 f.subplots_adjust(top=.83,bottom=.22,left=.087,right=.984,wspace=.38)
 for ax in axs:ax.grid(axis='y',color='#D0D6D9',lw=.5)
 return f,axs
P=pd.read_csv(root/'pair_audit.csv').query('D>=3')
P['fail']=P.bits>P.pair_bits
avg=P.groupby('D').mean(numeric_only=True)
f,(a,b)=panels()
for key,c,lab,m,style in [('bits',blue,'Exact','o','-'),('pair_bits',orange,'Pairwise','s','--')]:
 a.plot(avg.index,avg[key],color=c,label=lab,marker=m,lw=1.4,ms=3.6,ls=style)
a.set(xticks=[3,4,5,6],ylim=(1.65,3),yticks=[2,2.5,3],xlabel='Deadline (ticks)')
a.legend(frameon=False,loc='lower left',borderpad=0,handlelength=1.4)
a.set_title('(a) Mean width (bits)',loc='left')
bars=b.bar(avg.index,P.groupby('D').fail.sum(),color=green,width=.61)
b.set(xticks=[3,4,5,6],ylim=(0,39),yticks=[0,10,20,30],xlabel='Deadline (ticks)')
b.bar_label(bars,padding=1,fontsize=8);b.set_title('(b) Underestimates / 48',loc='left')
f.savefig(out/'deadline.png',dpi=600)
a=pd.read_csv(root/'profile.csv')
f,axes=panels()
for ax,key,title in zip(axes,['wall_ms','peak_MiB'],['(a) Cold time (ms)','(b) Peak RSS (MiB)']):
 for k,c,lab,m,style in [('PB',orange,'Z3','s','--'),('DP',blue,'Exact DP','o','-'),('GC',green,'Greedy','^',':')]:
  v=a[a.method==k].groupby('n')[key].median()
  ax.plot(range(4),v,color=c,label=lab,marker=m,lw=1.4,ms=3.5,ls=style)
 ax.set(xticks=range(4),xticklabels=['16','32','64','128'],xlabel='Histories',ylim=(0,500 if key=='wall_ms' else 50))
 ax.set_title(title,loc='left')
axes[1].legend(frameon=False,loc='center left',borderpad=.2,handlelength=1.7,labelspacing=.13)
f.savefig(out/'resources.png',dpi=600)

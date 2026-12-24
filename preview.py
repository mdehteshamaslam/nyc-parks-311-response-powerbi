"""Static preview, calculated independently from cleaned CSVs."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt,matplotlib.patches as p
R=Path(__file__).resolve().parents[1]
f=pd.read_csv(R/'data/FactRequest.csv').merge(pd.read_csv(R/'data/DimBorough.csv')).merge(pd.read_csv(R/'data/DimProblem.csv'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#18362c'})
fig=plt.figure(figsize=(15,10),facecolor='#f5f6f0',dpi=145)
def rect(x,y,w,h,color,edge='#e1e7dc'):
 fig.patches.append(p.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.004,rounding_size=0.008',transform=fig.transFigure,facecolor=color,edgecolor=edge,linewidth=1,zorder=-1))
def t(x,y,s,**kw):fig.text(x,y,s,**kw)
rect(.02,.86,.96,.115,'#143e31','#143e31');t(.04,.95,'NYC 311  /  PUBLIC SERVICE OPERATIONS',color='#a5d9bf',fontsize=10,fontweight='bold');t(.04,.908,'ParkPulse',color='white',fontsize=32,fontweight='bold');t(.04,.877,'Track parks service requests, closure performance and priority backlogs.',color='#c8e1d2',fontsize=11)
t(.95,.932,'APR–JUN 2025',ha='right',color='white',fontsize=16,fontweight='bold');t(.95,.904,'Department of Parks & Recreation',ha='right',color='#c4dfd0')
t(.03,.827,'Q2 2025  ·  All boroughs  ·  All reported problems',fontweight='bold',fontsize=12);t(.97,.827,'Source extract: 24 Dec 2026  |  7-day analytical benchmark',ha='right',fontsize=9,color='#65766e')
N=len(f); C=f.ClosedFlag.sum(); valid=f.DurationValid.sum(); fast=f.Within7Flag.sum(); med=f.DurationHours.median()/24
for i,(label,v,sub) in enumerate([('SERVICE REQUESTS',f'{N:,}',f'{N-C:,} not marked closed'),('MARKED CLOSED',f'{C/N:.1%}',f'{C:,} marked closed'),('MEDIAN CLOSURE TIME',f'{med:.1f} d',f'{valid:,} valid closed intervals'),('CLOSED WITHIN 7 DAYS',f'{fast/N:.1%}',f'{fast:,} within 7 days / {N:,} requests')]):
 x=.03+i*.238;rect(x,.705,.22,.10,'white');t(x+.014,.781,label,color='#65766e',fontsize=9,fontweight='bold');t(x+.014,.741,v,fontsize=25,fontweight='bold');t(x+.014,.719,sub,fontsize=8,color='#65766e')
rect(.03,.36,.53,.326,'white');rect(.58,.36,.39,.326,'white')
t(.045,.654,'Weekly intake & recorded closure',fontsize=15,fontweight='bold');t(.045,.633,'Creation week, status as of extract (not weekly throughput)',color='#65766e',fontsize=9)
dates=pd.to_datetime(f.CreatedDate);f['Week']=dates-pd.to_timedelta(dates.dt.weekday,unit='D')
w=f.groupby('Week').agg(total=('RequestKey','size'),closed=('ClosedFlag','sum'));x=range(len(w));ax=fig.add_axes([.064,.411,.475,.19],facecolor='white')
ax.bar(x,w.closed,color='#3a9872',label='Marked closed');ax.bar(x,w.total-w.closed,bottom=w.closed,color='#e0a14c',label='Not marked closed')
ax.set_xticks([0,4,8,13],['Mar 31','Apr 28','May 26','Jun 30'],fontsize=8);ax.set_yticks([0,1000,2000,3000],['0','1k','2k','3k'],fontsize=8);ax.tick_params(length=0);ax.grid(axis='y',alpha=.12);ax.set_axisbelow(True)
for sp in ax.spines.values():sp.set_visible(False)
ax.legend(loc='upper left',bbox_to_anchor=(0,1.18),frameon=False,ncol=2,fontsize=8)
peak=w.total.idxmax();t(.045,.378,f'Peak creation week: {peak.strftime("%b %d")} · {w.total.max():,} requests',color='#185844',fontweight='bold',fontsize=10)
t(.596,.654,'Borough workload',fontsize=15,fontweight='bold');t(.596,.633,'Request count / share marked closed',fontsize=9,color='#65766e')
b=f.groupby('Borough').agg(total=('RequestKey','size'),closed=('ClosedFlag','sum')).sort_values('total')
a=fig.add_axes([.69,.405,.21,.187],facecolor='white');a.barh(range(len(b)),b.total,color='#3a9872',height=.56);a.set_yticks(range(len(b)),b.index,fontsize=9);a.set_xticks([]);a.tick_params(length=0);a.set_xlim(0,b.total.max()*1.17)
for i,r in enumerate(b.itertuples()):a.text(r.total+160,i,f'{r.total:,}',va='center',fontsize=8,fontweight='bold');a.text(1.18*b.total.max(),i,f'{r.closed/r.total:.1%}',va='center',ha='left',fontsize=8,color='#65766e')
for sp in a.spines.values():sp.set_visible(False)
t(.596,.378,'Queens has the largest request volume.',fontsize=10,color='#185844',fontweight='bold')
rect(.03,.054,.94,.284,'white');t(.045,.31,'Problem performance',fontsize=15,fontweight='bold')
g=f.groupby('Problem').agg(n=('RequestKey','size'),closed=('ClosedFlag','sum'),med=('DurationHours','median'),fast=('Within7Flag','sum')).sort_values('n',ascending=False)
xs=[.05,.49,.61,.72,.82,.946]
for j,h in enumerate(['PROBLEM','REQUESTS','NOT MARKED CLOSED','CLOSED RATE','MEDIAN DAYS','WITHIN 7D / ALL']):t(xs[j],.281,h,fontsize=8,fontweight='bold',color='#65766e',ha='left' if not j else 'right')
for i,r in enumerate(g.head(6).itertuples()):
 y=.252-.028*i
 vals=[r.Index,f'{r.n:,}',f'{r.n-r.closed:,}',f'{r.closed/r.n:.1%}',f'{r.med/24:.1f}',f'{r.fast/r.n:.1%}']
 for j,v in enumerate(vals):t(xs[j],y,v,fontsize=9,ha='left' if not j else 'right')
t(.05,.070,'Priority review: Overgrown Tree/Branches, 1,646 requests not marked closed. Validate operational records before decisions.',fontsize=9,color='#185844',fontweight='bold')
t(.03,.025,'Source: NYC Open Data 311 service requests · DPR, Apr–Jun 2025 | Static preview. Open HTML for filtering and drill-down.',fontsize=8,color='#65766e')
fig.savefig(R/'preview.png',dpi=145,facecolor=fig.get_facecolor())

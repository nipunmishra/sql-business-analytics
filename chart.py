from pathlib import Path
import csv
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
p=Path(__file__).resolve().parent
rows=list(csv.DictReader((p/'monthly_revenue.csv').open()))
refund=list(csv.DictReader((p/'refund_rate.csv').open()))
plt.style.use('default')
fig, ax=plt.subplots(1,2,figsize=(11,4.5),gridspec_kw={'width_ratios':[2,1]})
fig.patch.set_facecolor('#f1f5f9')
for a in ax:
    a.set_facecolor('#ffffff');a.spines[['top','right','left']].set_visible(False);a.grid(axis='y',alpha=.2);a.set_axisbelow(True)
ax[0].plot([r['month'][5:] for r in rows],[int(r['revenue']) for r in rows],color='#0e7490',lw=3,marker='o')
ax[0].yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v/1e5:.1f}L'))
ax[0].set_title('Monthly net revenue (INR)',loc='left',fontweight='bold');ax[0].set_xlabel('Month in 2025')
values=[float(r['refund_value_pct']) for r in refund]
bars=ax[1].bar([r['channel'] for r in refund],values,color=['#0e7490','#334155','#64748b'])
ax[1].bar_label(bars,fmt='%.2f%%',padding=3);ax[1].set_ylim(0,9);ax[1].set_title('Refund value rate',loc='left',fontweight='bold')
fig.suptitle('E-COMMERCE | Revenue & retention analysis',x=.05,ha='left',fontsize=16,fontweight='bold',color='#0f172a')
fig.text(.05,.015,'Fictional demonstration dataset • Jan–Jun 2025',color='#475569')
fig.tight_layout(rect=(0,.045,1,.89));fig.savefig(p/'dashboard.png',dpi=140);plt.close(fig)

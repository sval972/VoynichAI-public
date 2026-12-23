from pathlib import Path
import os
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'cache/matplotlib')
import sys
sys.path.insert(0,str(Path.cwd()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load,dump
O=Path('results/E167/v1');assert load(O/'validation.json')['status']=='pass';assert not (O/'support_sensitivity.png').exists();M=load(O/'metrics.json');groups=('fit01','fit02','fit03','fit04');kinds=('full','unique','ambiguous');arms=('paired_4','mispaired_4');values={a:{g:[next(z['CER'] for z in M if (z['arm'],z['mode'],z['role'])==(a,'beam32',g+':'+k)) for k in kinds] for g in groups} for a in arms};fig,axes=plt.subplots(1,4,figsize=(12,4.5),sharey=True,constrained_layout=True)
for ax,g in zip(axes,groups):
 for a,color,style in zip(arms,('#4477aa','#cc6677'),('-','--')):ax.plot(range(3),[100*v for v in values[a][g]],style+'o',color=color,label='Correct labels' if a=='paired_4' else 'Wrong labels')
 ax.set_xticks(range(3),['Original','Unique','Shared'],rotation=25);ax.set_title(g.upper());ax.grid(axis='y',alpha=.25)
axes[0].set_ylabel('Character edits per 100 reference characters');axes[0].legend(fontsize=9);fig.suptitle('Fixed round800, empty weight4, beam32; exposed FIT lines');fig.savefig(O/'support_sensitivity.png',dpi=170);plt.close(fig);dump(O/'figure_values.json',values)

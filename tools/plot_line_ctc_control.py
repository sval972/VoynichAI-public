from pathlib import Path
import os,sys
os.environ['MPLCONFIGDIR']=str(Path('cache/matplotlib').resolve())
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
O=Path('results/E145/v1');rows=[z for z in load(O/'training_epochs.json') if 'original_fit_metrics' in z];s=load(O/'summary.json');fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for arm,color in [('paired','#2166ac'),('mispaired','#b35806')]:axes[0].plot([z['epoch'] for z in rows],[100*z['original_fit_metrics'][arm]['CER'] for z in rows],label=arm,color=color)
axes[0].set(xlabel='Balanced training epoch',ylabel='Fit codepoint error (%)',title='Both models still make many errors');axes[0].legend();axes[0].grid(alpha=.2)
labels=['Paired image','Mispaired labels','Paired blank image'];values=[100*s['final']['paired']['development']['CER'],100*s['final']['mispaired']['development']['CER'],100*s['final']['paired']['blank_development']['CER']];bars=axes[1].bar(labels,values,color=['#2166ac','#b35806','#777777']);axes[1].bar_label(bars,labels=[f'{v:.2f}%' for v in values],padding=3);axes[1].set(ylim=(0,105),ylabel='Development codepoint error (%)',title='Small advantage, no complete line correct');axes[1].tick_params(axis='x',labelrotation=12);fig.suptitle('E145: one already exposed known-script page; not Voynich reading');fig.savefig(O/'learning_control.png',dpi=170);print((O/'learning_control.png').resolve())

"""Plot only sealed-run E032 predictive aggregates; no new native computation."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_positional_inventory import load

def main():
 out=ROOT/'results/E032/v1';d=load(out/'results.json')['configurations']
 labels=[];base=[];baseline=[]
 for key,s in d.items():
  source,policy,_,panel=key.split('|');labels.append(source+' '+policy.replace('-v1','').replace('uncertain-','')+' / '+('EVA' if panel=='ALL_EVA' else 'standalone'))
  base.append(s['gain_vs_line']['BASE']*1000);baseline.append(s['gain_vs_line']['M2P']*1000)
 fig,axs=plt.subplots(1,2,figsize=(13.2,5.6),gridspec_kw={'width_ratios':[1.18,1]})
 ys=list(range(len(labels)));axs[0].barh([y-.17 for y in ys],base,height=.32,color='#007f86',label='Versus preceding-letters model')
 axs[0].barh([y+.17 for y in ys],baseline,height=.32,color='#afc6d8',label='Versus M2P baseline')
 axs[0].set_yticks(ys,labels,fontsize=9);axs[0].invert_yaxis();axs[0].set_xlabel('Bits saved per 1,000 original characters\n(equal weight per physical folio)')
 axs[0].set_title('Small gains survive registered sensitivities'+chr(10)+'Teal: versus BASE | Pale blue: versus M2P',fontsize=10);axs[0].grid(axis='x',alpha=.18);axs[0].set_axisbelow(True)
 for source,color in [('ZL','#007f86'),('IT','#b45320')]:
  for panel,style in [('ALL_EVA','-'),('STA_STANDALONE','--')]:
   s=d[source+'|strict-v1|witness_matched|'+panel];v=[1000*(f['BASE']-f['LINE']) for f in s['fold_mean_bpc'].values()]
   axs[1].plot(range(1,6),v,style,color=color,marker='o',markersize=4,label=source+' '+('EVA' if panel=='ALL_EVA' else 'standalone'))
 axs[1].axhline(0,color='black',linewidth=.8);axs[1].set_xticks(range(1,6));axs[1].set_xlabel('Existing training development fold (displayed 1–5)')
 axs[1].set_ylabel('LINE gain over BASE, bits / 1,000 characters');axs[1].set_title('Every primary fold improves; fold 3 is weak',fontsize=11);axs[1].legend(fontsize=8);axs[1].grid(alpha=.18)
 fig.suptitle('E032: line position helps predict original r/m spelling',fontsize=15,y=.98)
 fig.text(.5,.025,'Adaptive training evidence • correlated witnesses • supplied lengths • no sound, language or allograph identity established',ha='center',fontsize=9,color='#444444')
 fig.tight_layout(rect=(.015,.065,.99,.94));p=out/'prediction_summary_v2.png'
 if p.exists():raise FileExistsError('Preserve prior plot')
 fig.savefig(p,dpi=100);plt.close(fig)
if __name__=='__main__':main()

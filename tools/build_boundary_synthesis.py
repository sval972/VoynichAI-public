from pathlib import Path
import sys,os
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
from tools.run_positional_inventory import load,dump,sha
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=ROOT/'results/E110/v1';OUT.mkdir(parents=True,exist_ok=True)
PAPER=ROOT/'papers/boundary_prediction/v0.1';PAPER.mkdir(parents=True,exist_ok=True)
reg=load('data/metadata/E110_preregistration.json')
for p,h in reg['input_hashes'].items():assert sha(p)==h
cells=[];tables={};native=['IT_EVA','IT_STA','ZL_EVA','ZL_STA']
def cell(eid,keys,table,row,col,divide=None,integer=False):
 p=f'results/{eid}/v1/summary.json';d=load(p)
 for k in keys:d=d[k]
 v=d
 if divide:
  den=load(p)
  for k in divide:den=den[k]
  v/=den
 s=str(int(v)) if integer else f'{v:.6f}'
 cells.append(dict(id=f'{table}:{row}:{col}',source=p,sha256=sha(p),selector=keys,divide_selector=divide,value=v,display=s));return s
headers=['Source','Actual gain','Reference mean','Rank numerator','Denominator'];rows=[]
for i,r in enumerate(load('results/E104/v1/summary.json')):
 rows.append([r['source']]+[cell('E104',[i,k],'T1',r['source'],k,integer=k.startswith('rank')) for k in ['actual_gain','reference_mean','rank_numerator','rank_denominator']])
tables['T1']=(headers,rows)
rows=[]
for s in native:rows.append([s]+[cell('E105',[s,'ALL',k],'T2',s,k,divide=[s,'ALL','n'] if k.endswith('_sum') else None) for k in ['positive_sum','negative_sum','mean']])
tables['T2']=(['Configuration','Positive contribution','Negative contribution','Net gain'],rows)
for tid,eid,ks in [('T3','E106',['CTX_minus_QY','CTX_minus_YEND','CTX_minus_EDGE','QY_minus_EDGE']),('T4','E107',['CTX_minus_A','CTX_minus_R','R_minus_A','A_minus_AR']),('T5','E108',['CTX_minus_A','R_minus_A','A_minus_AR'])]:
 ss=native if eid!='E108' else list(load(f'results/{eid}/v1/summary.json'))
 rows=[[s]+[cell(eid,[s,'overall','ALL','gains',k],tid,s,k) for k in ks] for s in ss];tables[tid]=(['Configuration']+[k.replace('_minus_',' - ') for k in ks],rows)
rendered={}
for tid,(headers,rows) in tables.items():rendered[tid]='| '+' | '.join(headers)+' |\n|'+ '|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
for ax,k,title in zip(axes,['CTX_minus_A','CTX_minus_R'],['Immediate previous word','Second previous word']):
 for i,s in enumerate(native):
  vals=[]
  for f in range(5):
   cell('E107',[s,'folds',str(f),'ALL','gains',k],'FIG',s,f'{k}_fold{f}');vals.append(cells[-1]['value'])
  ax.scatter([i+(f-2)*.045 for f in range(5)],vals,color='#589bc4',s=25,alpha=.8)
  mean=load('results/E107/v1/summary.json')[s]['overall']['ALL']['gains'][k];ax.plot(i,mean,marker='_',markersize=20,color='#172a45',markeredgewidth=3)
 ax.axhline(0,color='gray',lw=.7);ax.set_xticks(range(4),native,rotation=20);ax.set_title(title);ax.grid(axis='y',alpha=.2)
axes[0].set_ylabel('CTX loss minus model loss (bits / target)')
fig.suptitle('Local q-event prediction: matched targets, adaptive development folds')
fig.text(.5,.01,'Dots: five reused source-fold means. Bars: pooled means. No confidence intervals.',ha='center',fontsize=9)
fig.tight_layout(rect=[0,.045,1,.95]);fig.savefig(PAPER/'distance_diagnostic.png',dpi=160);plt.close(fig)
dump(OUT/'cells.json',cells);dump(OUT/'tables.json',{k:dict(headers=h,rows=r) for k,(h,r) in tables.items()})
s=(PAPER/'manuscript_template.md').read_text(encoding='utf-8-sig')
for tid,t in rendered.items():assert s.count('{{'+tid+'}}')==1;s=s.replace('{{'+tid+'}}',t)
(PAPER/'manuscript.md').write_text(s,encoding='utf-8');print(len(cells),'numeric cells')

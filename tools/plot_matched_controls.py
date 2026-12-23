"""Create descriptive scientific figures and a complete compact table from saved E004b results."""
import csv,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['MPLCONFIGDIR']=str(ROOT/'.cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=ROOT/'results/E004b/v1/results.json';result=json.loads(p.read_text('utf-8'))
sources=result['sources'];out=ROOT/'results/E004b/v1'
def metric(name,panel,budget,key):return next(s for s in sources[name]['summaries'] if (s['panel'],s['budget'])==(panel,budget))['metrics'][key]
rows=[]
for name,r in sources.items():
    row={'source':name,'kind':r['metadata']['kind']}
    for prefix,panel,budget,key in [('window_h2','windows',2048,'h2_difference'),('within_paired_h2','within_token',512,'h2_paired_context'),('token_ttr','tokens',256,'type_token_ratio'),('token_mean_length','tokens',256,'mean_length')]:
        m=metric(name,panel,budget,key);row[prefix]=m['mean'];row[prefix+'_low'],row[prefix+'_high']=m['resampling_2.5_97.5']
    rows.append(row)
with (out/'compact_summary.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
selected=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1','Casebook_norm','Casebook_diplomatic','Codex_Wormianus_fac','Codex_Wormianus_dip','Necrologium_fac','Necrologium_dip']
labels=['ZL strict','ZL split','ZL join','IT (all three views)','Casebook norm','Casebook diplomatic','Wormianus fac','Wormianus dip','Necrologium fac *','Necrologium dip *']
fig,axes=plt.subplots(1,2,figsize=(10,6),sharey=True)
for ax,panel,budget,key,title in zip(axes,['windows','within_token'],[2048,512],['h2_difference','h2_paired_context'],['Space-inclusive local windows\n2,048 sampled codepoints','Inside-token bigrams\n512 sampled occurrences']):
    for i,name in enumerate(selected):
        m=metric(name,panel,budget,key);mean=m['mean'];lo,hi=m['resampling_2.5_97.5'];color='#146f9e' if i<4 else '#ad5423'
        ax.errorbar(mean,i,xerr=[[mean-lo],[hi-mean]],fmt='o',color=color,capsize=3,markersize=5)
    ax.set_yticks(range(len(labels)),labels);ax.set_ylim(len(labels)-.4,-.6);ax.set_xlabel('Bits');ax.set_title(title,fontsize=12)
    ax.spines[['top','right']].set_visible(False);ax.axhline(3.5,color='#bbbbbb',lw=.7);ax.grid(axis='x',alpha=.15)
fig.suptitle('Lower local character uncertainty persists in these comparisons',fontsize=14,y=.98)
fig.text(.02,.025,'Bars: 2.5–97.5% resampling ranges, not population confidence intervals. * Small supplementary Latin control.\nEVA / Unicode codepoints are not established common glyph units. Historical pairs are correlated.',fontsize=9)
fig.subplots_adjust(left=.23,right=.98,top=.84,bottom=.17,wspace=.15)
for ext in ['png','svg']:fig.savefig(out/f'historical_comparison.{ext}',dpi=160)
plt.close(fig)
selected=['ZL|strict-v1']+[f'{kind}|{seed}' for kind in ['iid','markov','copy_mutate'] for seed in [20260927,20260928,20260929]]
labels=['ZL strict']+[f'{label}, seed {i+1}' for label in ['IID','Markov','Copy-mutate'] for i in range(3)]
fig,axes=plt.subplots(1,3,figsize=(11,6),sharey=True)
specs=[('within_token',512,'h2_paired_context','Within-token uncertainty','Bits'),('windows',2048,'h2_difference','Space-inclusive uncertainty','Bits'),('tokens',256,'type_token_ratio','Token diversity','Distinct / 256 tokens')]
for ax,(panel,budget,key,title,xlabel) in zip(axes,specs):
    ref=metric('ZL|strict-v1',panel,budget,key);ax.axvspan(*ref['resampling_2.5_97.5'],color='#146f9e',alpha=.1)
    for i,name in enumerate(selected):
        m=metric(name,panel,budget,key);mean=m['mean'];lo,hi=m['resampling_2.5_97.5'];color='#146f9e' if i==0 else '#ac5525'
        ax.errorbar(mean,i,xerr=[[mean-lo],[hi-mean]],fmt='o',color=color,capsize=3,markersize=5)
    ax.set_yticks(range(10),labels);ax.set_ylim(9.6,-.6);ax.set_xlabel(xlabel);ax.set_title(title,fontsize=11)
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.15)
fig.suptitle('Matching one entropy measure does not reproduce token reuse',fontsize=14,y=.98)
fig.text(.02,.025,'All generators inherit the ZL strict token-length and locus template and fit training data. No held-out prediction.\nBars: conditional resampling ranges; blue band: ZL strict range. Three fixed generator seeds are shown separately.',fontsize=9)
fig.subplots_adjust(left=.16,right=.98,top=.86,bottom=.17,wspace=.15)
for ext in ['png','svg']:fig.savefig(out/f'generator_comparison.{ext}',dpi=160)
plt.close(fig)
files=['compact_summary.csv']+[f'{name}.{ext}' for name in ['historical_comparison','generator_comparison'] for ext in ['png','svg']]
manifest={'source_result_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,'artifacts':{f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in files}}
(out/'presentation_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('Two figures and complete compact table saved; source results unchanged.')

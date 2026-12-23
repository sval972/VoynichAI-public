"""E008 figure: paired measurement scales on identical training loci."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.environ['MPLCONFIGDIR']=str(ROOT/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from tools.run_development_models import load
base=ROOT/'results/E008/v1';result=load(base/'results.json')
names=['ZL|strict-v1','ZL|uncertain-split-v1','ZL|uncertain-join-v1','IT|strict-v1'];labels=['ZL strict','ZL split','ZL join','IT (all policies)']
fig,axs=plt.subplots(2,2,figsize=(11,8),layout='constrained')
for row,weight in enumerate(['locus','folio']):
    for col,endpoint in enumerate(['first','last']):
        ax=axs[row,col]
        for i,n in enumerate(names):
            d=result['views'][n]['contrasts'][weight];a=d['eva_'+endpoint];b=d['sta_'+endpoint]
            ax.plot([a,b],[i,i],color='#aab3bd',lw=2,zorder=1)
            ax.scatter(a,i,s=70,color='#245780',label='EVA codepoints' if i==0 else None,zorder=3)
            ax.scatter(b,i,s=70,color='#c36328',marker='s',label='STA units' if i==0 else None,zorder=3)
            ax.annotate(f'{a:+.3f}',(a,i),xytext=(0,-16),textcoords='offset points',ha='center',fontsize=9,color='#245780')
            ax.annotate(f'{b:+.3f}',(b,i),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9,color='#9d4617')
        ax.axvline(0,color='#63707b',ls='--',lw=1);ax.set_yticks(range(4),labels);ax.set_ylim(3.5,-.5)
        ax.set_xlim((.15,.65) if endpoint=='first' else (-.56,.27));ax.grid(axis='x',alpha=.15)
        ax.set_title(('First' if endpoint=='first' else 'Last')+' token minus interior mean\n'+('Equal-locus mean' if weight=='locus' else 'Equal-folio mean'),fontsize=12)
        ax.set_xlabel('Length contrast in each indicated counting unit')
axs[0,0].legend(loc='lower right',fontsize=9)
fig.suptitle('Changing the counting unit affects the ending pattern\nSame passages and token boundaries; exact reversible conversion',fontsize=16)
fig.supxlabel('Descriptive sensitivity, not a significance test. STA groups are documented encoding units, not proven historical letters.',fontsize=10)
fig.savefig(base/'unit_length_sensitivity.png',dpi=160);fig.savefig(base/'unit_length_sensitivity.svg')
print('Figure saved')

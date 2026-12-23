"""E019 source coverage and the failed translation gate; no linguistic score."""
import json,os
from pathlib import Path
R=Path(__file__).resolve().parents[1];os.environ['MPLCONFIGDIR']=str(R/'logs/matplotlib_cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
b=R/'results/E019/v1';s=json.loads((b/'summary.json').read_text(encoding='utf-8'));d=json.loads((b/'translation_link_diagnosis.json').read_text(encoding='utf-8'))
fig,ax=plt.subplots(1,2,figsize=(12,5.7),gridspec_kw={'width_ratios':[1.2,1]})
labels=['Selected records','Fetched and parsed','Supported folio key'];values=[s['selected'],s['parsed'],sum(s['physical_folio_keys'].values())]
ax[0].barh(range(3),values,color=['#176c91','#176c91','#557f66']);ax[0].set_yticks(range(3),labels);ax[0].invert_yaxis();ax[0].set_xlim(0,290)
for i,v in enumerate(values):ax[0].text(v+4,i,str(v),va='center')
ax[0].set_title('Source coverage',fontweight='bold');ax[0].set_xlabel('Records, not independent manuscripts');ax[0].grid(axis='x',alpha=.15)
labels=['Division to division','Phrase to phrase'];values=[d['translation_target_tag_pairs']['div|div'],d['translation_target_tag_pairs']['foreign|seg']]
ax[1].barh(range(2),values,color=['#557f66','#a54830']);ax[1].set_yticks(range(2),labels);ax[1].invert_yaxis();ax[1].set_xlim(0,24)
for i,v in enumerate(values):ax[1].text(v+.4,i,str(v),va='center')
ax[1].set_title('Translation links',fontweight='bold');ax[1].set_xlabel('Link occurrences');ax[1].grid(axis='x',alpha=.15)
fig.suptitle('The fixed historical sample has broad coverage, but translation handling must expand',fontsize=13,fontweight='bold',y=.98)
fig.text(.5,.10,'219 provisional physical folios across 54 manuscript identifiers. 32 records fail the conservative location rule.',ha='center',fontsize=10)
fig.text(.5,.05,'19 phrase links in 17 files fail the frozen division-only gate. This is a limitation of our rule, not a claim of defective source XML.',ha='center',fontsize=9.5)
fig.tight_layout(rect=[0,.15,1,.94]);fig.savefig(b/'source_readiness.png',dpi=150);fig.savefig(b/'source_readiness.svg');plt.close(fig)

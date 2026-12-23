from pathlib import Path
import json,math,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd();O=ROOT/'results/E219/v1';rows=json.loads((O/'base.json').read_text(encoding='utf-8-sig'));out=O/'figures';out.mkdir(exist_ok=True)
def row(mode):return next(z for z in rows if z['p']==[1,2] and z['mode']==mode)
def bits(sig):return sum((n/d)*math.log2(int(p)) for p,(n,d) in sig.items())
c,s=row('coded'),row('within_word_shuffle');left=[[bits(v) for v in z['measurement']['positional']] for z in (c,s)];right=[[bits(z['measurement'][k]) for k in ('common_bigram','common_trigram')] for z in (c,s)]
assert left==[[0,0,0,1],[2.25]*4] and right[0]==[.5,.5] and abs(right[1][0]-(math.log2(3)+.25))<1e-12 and right[1][1]==1.25
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
fig,axes=plt.subplots(1,2,figsize=(10,4.5),gridspec_kw={'width_ratios':[1.2,1]});colors=['#3567ad','#e1a33a'];labels=['Fixed code words','Within-word shuffle']
for ax,data,positions in [(axes[0],left,list(range(4))),(axes[1],right,list(range(2)))]:
 for j,values in enumerate(data):
  x=[v+(j-.5)*.34 for v in positions];bars=ax.bar(x,values,.32,label=labels[j],color=colors[j])
  ax.bar_label(bars,labels=[f'{v:.3f}'.rstrip('0').rstrip('.') if v else '0' for v in values],padding=3,fontsize=9)
 ax.set_ylim(0,2.6);ax.set_ylabel('Bits per scored glyph');ax.set_xticks(positions);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
axes[0].set_xticklabels(['1','2','3','4']);axes[0].set_xlabel('Position inside a four-glyph code word');axes[0].set_title('Code format imposes positional predictability')
axes[1].set_xticklabels(['Bigram','Trigram']);axes[1].set_xlabel('Both score positions 3 and 4');axes[1].set_title('Compare the same prediction positions')
handles,legend_labels=axes[0].get_legend_handles_labels();fig.legend(handles,legend_labels,loc='upper center',bbox_to_anchor=(.5,.925),ncol=2,frameon=False,fontsize=10)
fig.suptitle('E219: known random letters encoded as A → qroa, B → qrob',fontsize=12);fig.text(.5,.015,'Equal-probability IID plaintext. Exact calculations; no Voynich corpus or historical-key inference.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.06,1,.84])
for ext in ('png','svg'):
 p=out/('position_context_v2.'+ext);assert not p.exists();fig.savefig(p,dpi=170)
plt.close(fig)
meta=dict(status='numeric_pass_visual_QA_pending',builder_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),base_sha256=hashlib.sha256((O/'base.json').read_bytes()).hexdigest(),position_bits=left,common_context_bits=right,common_scored_positions=[3,4],source_p=[1,2],source_free=True,figure_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.suffix in ('.png','.svg')})
(O/'figure_numeric_validation_v2.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8');print(dict(status='rendered',position_bits=left,common_context_bits=right))
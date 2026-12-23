from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E270_control_spec import PAIRS,encode,summarize
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E267_control_spec import toy_training
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource as Source
from src.statistics.surface_density_comparison import compare_probabilities

def prior(source,counts,word,mixed):
    p=source.probability(word)
    if not mixed:return p
    den=F(sum(counts.values()))+F(len(counts),2)
    return p/10+(F(9,10)*(counts[word]+F(1,2))/den if word in counts else F())

o=Path('results/E270/v1');reg=load('data/metadata/E270_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();wc=Counter(r['facs'] for r in toy_training());m=Source(wc);mass=[]
for label,mixed in (('RAW_M2',False),('RAW_LEX90_M2_10',True)):
    complete=sum((prior(m,wc,''.join(s),mixed) for n in range(5) for s in product('abxyz',repeat=n)),F());survival=sum((m.prefix_probability(''.join(s)) for s in product('abxyz',repeat=5)),F())*(F(1,10) if mixed else F(1));assert complete+survival==1;mass.append(encode(dict(model=label,complete_word_cases=781,surviving_prefix_cases=3125,complete_mass=complete,surviving_mass=survival,combined_mass=complete+survival)))
dump(o/'sourcefree_RAW_mass.json',mass)
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');old=readgz('results/E269/v1/inverse_records.jsonl.gz');models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];fitted=[];out=[]
for mr in models:
    held=mr['fold'];wc=Counter(source[i]['facs'] for i in mr['fitting_source_indices']);m=Source(wc);fitted.append(encode(dict(fold=held,source=m.model_counts(),RAW_vocabulary_counts=[dict(surface=w,count=n) for w,n in sorted(wc.items())])))
    for index,r in enumerate(old):
        if r['fold']!=held:continue
        label=r['prior'];rawlabel=PAIRS[label];pr=prior(m,wc,r['surface'],rawlabel!='RAW_M2');canonical=F(*r['analysis']['evidence']);base={k:v for k,v in r.items() if k not in ('analysis','truth','prior')}
        out.append(encode(dict(**base,E269_inverse_index=index,pair=label,RAW_model=rawlabel,original_reference=targets[r['target_index']]['original_reference'],RAW_EOS_component=m.probability(r['surface']),comparison=compare_probabilities(canonical,pr))))
    dump(o/'progress.json',dict(fold=held,comparison_records=len(out),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
    if time.perf_counter()-begin>600:savegz(o/'incomplete_comparisons.jsonl.gz',out);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
assert len(out)==600;savegz(o/'RAW_source_models.jsonl.gz',fitted);savegz(o/'comparison_records.jsonl.gz',out);dump(o/'summary.json',summarize(out));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])

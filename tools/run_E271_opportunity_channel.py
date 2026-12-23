from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.E271_control_spec import CHANNELS,PRIORS,encode,summarize
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E267_control_spec import toy_training,toy_record
from src.statistics.opportunity_abbreviation_channel import OpportunityAbbreviationChannel as Channel,ChoiceFitError
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Old
from src.statistics.surface_density_comparison import compare_probabilities

def channel_pair(markers,rows):
    position=Channel(markers,'OPPORTUNITY_POSITION').fit(rows);pooled=Channel(markers,'OPPORTUNITY_POOL');pooled.fits={'POOL':position.fits['POOL']};pooled.training_statistics={'POOL':position.training_statistics['POOL']};pooled.training_events=position.training_events
    return {'OPPORTUNITY_POOL':pooled,'OPPORTUNITY_POSITION':position}

def full_outputs(channel,text):
    outputs=defaultdict(F);paths=0
    def recurse(i,raw,p):
        nonlocal paths
        if i==len(text):outputs[raw]+=p;paths+=1;return
        for e,q in channel.choices(text,i):recurse(i+len(e[1]),raw+e[2],p*q)
    recurse(0,'',F(1));return outputs,paths

def analysis(old,channel):
    candidates=[];masses={};lengths=defaultdict(F)
    for previous in old['analysis']['candidates']:
        word=previous['canonical'];q=channel.probability(old['surface'],word);assert q>0;prior=F(*previous['source_prior']);masses[word]=q*prior;candidates.append((word,q,prior))
    z=sum(masses.values(),F());mode=min(masses,key=lambda w:(-masses[w],w)) if masses else None
    for w,p in masses.items():lengths[len(w)]+=p
    return dict(prior=old['prior'],positive_canonical_words=len(masses),evidence=z,supported=bool(z),mode=mode,max_word_posterior=masses[mode]/z if mode is not None else None,length_posterior={n:p/z for n,p in sorted(lengths.items())} if z else {},candidates=[dict(canonical=w,channel_probability=q,source_prior=prior,joint_mass=masses[w],posterior=masses[w]/z) for w,q,prior in candidates])

o=Path('results/E271/v1');reg=load('data/metadata/E271_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();toy=toy_training();markers=Old('FULL').fit(toy).markers;tp=channel_pair(markers,toy);mass=[];outputcases=paths=0
for label,channel in tp.items():
    for size in range(6):
        for seq in product('ab',repeat=size):
            text=''.join(seq);outputs,npaths=full_outputs(channel,text);assert sum(outputs.values(),F())==1
            for raw,p in outputs.items():assert channel.probability(raw,text)==p;mass.append(encode(dict(channel=label,canonical=text,surface=raw,probability=p)))
            outputcases+=len(outputs);paths+=npaths
savegz(o/'sourcefree_probabilities.jsonl.gz',mass);dump(o/'sourcefree_counts.json',dict(canonical_model_cases=126,output_checks=outputcases,action_paths=paths,conditional_mass_one=True));dump(o/'sourcefree_fits.json',encode(tp['OPPORTUNITY_POSITION'].model_parameters()))
base=[toy_record(['',''],[('x','aa')])]*9+[toy_record(['aa'],[])];extra=[toy_record(['ab'],[])]*1000;markers=Old('FULL').fit(base).markers;a=channel_pair(markers,base);b=channel_pair(markers,base+extra);old=Old('FULL').fit(base+extra)
assert a['OPPORTUNITY_POOL'].fits['POOL']['weights']==b['OPPORTUNITY_POOL'].fits['POOL']['weights'];newprob=b['OPPORTUNITY_POOL'].probability('x','aa');oldprob=old.probability('x','aa');assert abs(newprob-F(9,10))<abs(oldprob-F(9,10));dump(o/'opportunity_control.json',encode(dict(eligible_marked=9,eligible_literal=1,unrelated_literal_words=1000,new_probability=newprob,old_probability=oldprob,true_rate=F(9,10),weight_invariant=True)))
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');targets=readgz('results/E268/v1/selected_targets.jsonl.gz');oldinverse=readgz('results/E269/v1/inverse_records.jsonl.gz');old_density=readgz('results/E270/v1/comparison_records.jsonl.gz');density_lookup={r['E269_inverse_index']:r for r in old_density};models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];fitted=[];out=[];density=[]
try:
    for mr in models:
        held=mr['fold'];pair=channel_pair(mr['model']['markers'],[source[i] for i in mr['fitting_source_indices']]);fitted.append(encode(dict(fold=held,fitting_source_indices=mr['fitting_source_indices'],model=pair['OPPORTUNITY_POSITION'].model_parameters())));savegz(o/'fitted_models_progress.jsonl.gz',fitted)
        print(dict(fold=held,fit_residuals={c:r['max_abs_gradient'] for c,r in pair['OPPORTUNITY_POSITION'].fits.items()},seconds=time.perf_counter()-begin),flush=True)
        for index,old in enumerate(oldinverse):
            if old['fold']!=held:continue
            for label,channel in pair.items():
                a=analysis(old,channel);truth=None
                if old['kind']=='ORIGINAL':
                    trueword=targets[old['target_index']]['original_reference']['dipl'];ps={c['canonical']:c['posterior'] for c in a['candidates']};truth=dict(positive_candidate=trueword in ps,exact_mode=a['mode']==trueword,posterior=ps.get(trueword,F()))
                base={k:v for k,v in old.items() if k not in ('analysis','truth')};out.append(encode(dict(**base,E269_inverse_index=index,channel=label,analysis=a,truth=truth)))
                dd=density_lookup[index];dbase={k:v for k,v in dd.items() if k not in ('comparison','RAW_EOS_component')};density.append(encode(dict(**dbase,channel=label,comparison=compare_probabilities(a['evidence'],F(*dd['comparison']['RAW_probability'])))))
            if len(out)%40==0:
                dump(o/'progress.json',dict(fold=held,inverse_records=len(out),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
                if time.perf_counter()-begin>1200:raise ChoiceFitError('phase time cap')
except ChoiceFitError as e:
    savegz(o/'incomplete_inverse_records.jsonl.gz',out);savegz(o/'incomplete_density_comparisons.jsonl.gz',density);dump(o/'incomplete.json',encode(dict(gates_not_scored=True,reason=str(e),fold=held,failed_fit_trace=e.trace,failed_theta=e.theta,failed_training_details=e.training_details)));raise
assert len(out)==1200 and len(density)==1200;savegz(o/'fitted_models.jsonl.gz',fitted);savegz(o/'inverse_records.jsonl.gz',out);savegz(o/'density_comparison_records.jsonl.gz',density);dump(o/'summary.json',summarize(out,density,load('results/E269/v1/summary.json'),load('results/E270/v1/summary.json')));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])

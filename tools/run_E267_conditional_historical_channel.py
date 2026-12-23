from pathlib import Path
from collections import defaultdict
from itertools import product
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Model,aligned_events
from tools.E267_control_spec import VARIANTS,fold,decision,toy_training,summarize


def enumerate_surface(m,text):
    outputs=defaultdict(F);paths=0
    def visit(i,surface,p):
        nonlocal paths
        if i==len(text):outputs[surface]+=p;paths+=1;return
        for e,q in m.choices(text,i):visit(i+len(e[1]),surface+e[2],p*q)
    visit(0,'',F(1));return dict(outputs),paths


o=Path('results/E267/v1');reg=load('data/metadata/E267_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();toy=[];toy_cases=toy_outputs=toy_paths=0
for label in VARIANTS:
    m=Model(label).fit(toy_training())
    for size in range(7):
        for seq in product('ab',repeat=size):
            text=''.join(seq);outputs,paths=enumerate_surface(m,text);assert sum(outputs.values(),F())==1
            for surface,p in outputs.items():assert m.probability(surface,text)==p;toy.append(dict(variant=label,canonical=text,surface=surface,probability_fraction=[p.numerator,p.denominator]))
            toy_cases+=1;toy_outputs+=len(outputs);toy_paths+=paths
savegz(o/'sourcefree_probabilities.jsonl.gz',toy);dump(o/'sourcefree_counts.json',dict(canonical_model_cases=toy_cases,distinct_output_checks=toy_outputs,enumerated_action_paths=toy_paths,all_conditional_mass_one=True))
source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');decisions=[decision(r) for r in source];savegz(o/'source_decisions.jsonl.gz',decisions)
indices=[i for i,d in enumerate(decisions) if d['eligible']];models=[];predictions=[]
for held in range(5):
    fitting=[i for i in indices if decisions[i]['fold']!=held];target=[i for i in indices if decisions[i]['fold']==held];assert fitting and target
    fitted={label:Model(label).fit(source[i] for i in fitting) for label in VARIANTS}
    assert set(fitted['MODE'].markers)<=set(fitted['FULL'].markers) and fitted['FULL'].markers==fitted['FULL_POSITION'].markers
    for label,m in fitted.items():models.append(dict(fold=held,variant=label,fitting_source_indices=fitting,target_source_indices=target,model=m.model_counts()))
    for index in target:
        r=source[index];scores={label:m.score(r['facs'],r['dipl']) for label,m in fitted.items()};assert not scores['MODE']['supported'] or scores['FULL']['supported'];assert scores['FULL']['supported']==scores['FULL_POSITION']['supported']
        assert bool(r['spans'])==(r['facs']!=r['dipl'])
        predictions.append(dict(source_index=index,fold=held,changed=bool(r['spans']),original_reference=r,original_events=[dict(context=c,event=list(e)) for c,e in aligned_events(r)],models=scores))
        if len(predictions)%1000==0:
            dump(o/'progress.json',dict(held_fold=held,predictions=len(predictions),seconds=time.perf_counter()-begin));print(load(o/'progress.json'),flush=True)
            if time.perf_counter()-begin>900:savegz(o/'incomplete_predictions.jsonl.gz',predictions);dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
    dump(o/'progress.json',dict(held_fold=held,predictions=len(predictions),seconds=time.perf_counter()-begin))
savegz(o/'prediction_records.jsonl.gz',predictions);savegz(o/'fold_models.jsonl.gz',models);dump(o/'summary.json',summarize(predictions,decisions));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])

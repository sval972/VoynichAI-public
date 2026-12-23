from pathlib import Path
import sys,gzip,json,time,collections,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.positive_constraint_extension import derive_extension
p=load('data/metadata/E613_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E613_input_freeze.json')['bindings']);check_guard('E613_POSITIVE_EXTENSION_FIXTURE_PREPARATION');out=Path('results/E613/v1');(out/'decision_batches').mkdir(exist_ok=False);start=time.monotonic();batch=[];paths=[];processed=0;counts=collections.Counter();phase_counts={};cut=False
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
def decisions(eid):
    for path in load('results/'+eid+'/v1/summary.json')['decision_batches']:yield from read(path)
def flush():
    if not batch:return
    path=out/'decision_batches'/f'batch_{len(paths):04d}.jsonl.gz';savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=processed,registered=1119540,counts=dict(counts),phase_counts={k:dict(v) for k,v in phase_counts.items()},seconds=time.monotonic()-start))
for eid,old_family in [('E598','ORDINARY'),('E606','FORMAL_UD')]:
    verify_bindings(load('data/metadata/'+eid+'_output_freeze.json')['bindings']);models={m['model_id']:m for m in load('results/'+eid+'/v1/models.json')};old_results=decisions(eid)
    for q in read('results/E598/v1/queries.jsonl.gz'):
        if time.monotonic()-start>=p['max_seconds']:cut=True;break
        old=next(old_results);assert old['query_id']==q['query_id'] and old['model_id']==q['model_id'];m=models[q['model_id']];s=m['spec'];alphabet=s['atom_alphabet'][:2];universe=alphabet+[''.join(v) for v in itertools.product(alphabet,repeat=2)];mask=1+q['query_id']%63;added=[raw for bit,raw in enumerate(universe) if mask>>bit&1];target=dict(s,observed_option_groups=s['observed_option_groups']+[added]);queries=list(q['constraints']);words=sorted(set(map(tuple,s['plaintext_words'])));raws=sorted({raw for g in target['observed_option_groups'] for raw in g},key=lambda r:(len(r),r))
        if q['query_id']%2:queries.append([list(words[q['query_id']%len(words)]),raws[(q['query_id']//7)%len(raws)]])
        for family in ['ORDINARY','FORMAL_UD']:
            result=derive_extension(s,target,q['constraints'],queries,old['result']['status'],old_family,family,eid+':'+str(q['query_id']),old['result']['witness']);batch.append(dict(source_experiment=eid,query_id=q['query_id'],model_id=q['model_id'],target_family=family,result=result));processed+=1;counts[result['status']]+=1;phase_counts.setdefault(eid+':'+family,collections.Counter())[result['status']]+=1
            if len(batch)>=1000:flush()
        if processed%20000==0:print(dict(processed=processed,counts=dict(counts),seconds=time.monotonic()-start),flush=True)
    if cut:break
flush();assert sum(s.stat().st_size for s in out.rglob('*') if s.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if processed==1119540 else 'TIME_CENSORED',processed=processed,registered=1119540,counts=dict(counts),phase_counts={k:dict(v) for k,v in phase_counts.items()},decision_batches=paths,seconds=time.monotonic()-start,no_solver_or_native_input=True,old_outcomes_used_as_explicit_proof_premises=True));print(dict(processed=processed,counts=dict(counts)))

from pathlib import Path
import sys,json,gzip,subprocess,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_prediction import predict
p=load('data/metadata/E476_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E476/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_prediction'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 10 tests' in q.stderr
systems=load('results/E475/v1/selected_systems.json');allrows=[];summaries=[]
for sid,system in enumerate(systems):
    body=json.loads(gzip.decompress(Path(p['cohort'][sid//3]['path']).read_bytes()).decode('utf8'))
    pack=body['views'][p['modes'][sid%3]]
    texts=[''.join(pack['key'][u] for u in row) for row in pack['encoded']]
    cases=load('results/E475/v1/system_'+str(sid).zfill(2)+'.json')['cases']
    case=next(v for v in cases if v['control']=='correct')
    observed=[u for u,v in system['observed_truth_key']]
    indices=[i for i in range(max(system['source_word_indices'])+1,len(texts))
             if len(pack['encoded'][i])<=8 and len(texts[i])<=24]
    rows=[]
    for pos,index in enumerate(indices):
        r=predict(pack['encoded'][index],case['solutions'],case['status'],observed)
        target=texts[index];wrong=texts[indices[(pos+1)%len(indices)]]
        r.update(system_id=sid,source_word_index=index,encoded=pack['encoded'][index],
                 truth=target,wrong_target=wrong,truth_in_candidates=target in r['candidate_readings'],
                 wrong_target_in_candidates=wrong in r['candidate_readings'])
        if r['certified_model_unique_reading']:assert r['candidate_readings']==[target]
        rows.append(r)
    dump(o/('system_'+str(sid).zfill(2)+'.json'),rows);allrows.extend(rows)
    counts=collections.Counter(r['classification'] for r in rows)
    summaries.append(dict(system_id=sid,name=system['name'],mode=system['mode'],
                          queries=len(rows),classifications=dict(counts),
                          partial_unanimity_wrong=sum(r['classification']=='PARTIAL_LIST_UNANIMITY_UNCERTIFIED' and not r['truth_in_candidates'] for r in rows),
                          complete_unique_correct=sum(r['certified_model_unique_reading'] and r['truth_in_candidates'] for r in rows),
                          wrong_target_unique_hits=sum(r['certified_model_unique_reading'] and r['wrong_target_in_candidates'] for r in rows)))
counts=collections.Counter(r['classification'] for r in allrows)
dump(o/'summary.json',dict(status='pass_execution',systems=summaries,total_queries=len(allrows),
 classifications=dict(counts),partial_unanimity_wrong=sum(v['partial_unanimity_wrong'] for v in summaries),
 complete_unique_correct=sum(v['complete_unique_correct'] for v in summaries),
 wrong_target_unique_hits=sum(v['wrong_target_unique_hits'] for v in summaries),
 TRAIN_continuation_not_pristine_validation=True,body_seconds=time.monotonic()-start,
 native_values=False,language_or_meaning_not_inferred=True))
print({k:v for k,v in load(o/'summary.json').items() if k!='systems'})

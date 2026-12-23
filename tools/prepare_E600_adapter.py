from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E600_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E600/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_positive_option_capacity_adapter'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==8
models={m['model_id']:m for m in load('results/E598/v1/models.json')}
with gzip.open('results/E598/v1/queries.jsonl.gz','rt',encoding='utf8') as f:queries=[json.loads(line) for line in f]
binary={};target=[];rename={'\ue300':'0','\ue301':'1'}
def identity(m,constraints):return (m['profile'],m['group_configuration'],json.dumps(constraints,separators=(',',':')))
for path in load('results/E598/v1/summary.json')['decision_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            row=json.loads(line);q=queries[row['query_id']];m=models[row['model_id']]
            if m['mode']=='BINARY' and m['group_configuration']<95:binary.setdefault(identity(m,q['constraints']),[]).append((q,row))
            elif m['mode']=='PUA_EXTRA':target.append((q,row))
controls=[];audit=[];used={}
for q,prior_target in target:
    m=models[q['model_id']];mapped=[[word,''.join(rename[c] for c in raw)] for word,raw in q['constraints']];key=identity(m,mapped);offset=used.get(key,0);source_q,source= binary[key][offset];used[key]=offset+1;controls.append(dict(case_id=len(controls),source_query_id=source_q['query_id'],target_query_id=q['query_id'],source_spec=models[source_q['model_id']]['spec'],target_spec=m['spec'],source_queries=source_q['constraints'],target_queries=q['constraints'],source_result=source['result']));audit.append(dict(case_id=len(audit),target_query_id=q['query_id'],prior_target_result=prior_target['result']))
assert len(controls)==9489;savegz(out/'controls.jsonl.gz',controls);savegz(out/'target_prior_AUDIT_ONLY.jsonl.gz',audit);paths=[(out/'controls.jsonl.gz').as_posix(),(out/'fixtures.stderr.txt').as_posix()];target_path=Path('data/metadata/E600_input_freeze.json');assert not target_path.exists();dump(target_path,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_option_transfer=True,bindings={s:sha(s) for s in paths},audit_only_bindings={(out/'target_prior_AUDIT_ONLY.jsonl.gz').as_posix():sha(out/'target_prior_AUDIT_ONLY.jsonl.gz')},controls=9489));print(dict(controls=9489,fixtures=8))

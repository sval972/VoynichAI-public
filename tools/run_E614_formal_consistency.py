from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.positive_constraint_extension import derive_extension
p=load('data/metadata/E614_preregistration.json');verify_bindings(p['bindings']);frozen=load('data/metadata/E614_input_freeze.json');verify_bindings(frozen['bindings']);verify_bindings(frozen['source_file_bindings']);check_guard('E614_FORMAL_FAMILY_INPUT_PREPARATION');out=Path('results/E614/v1');(out/'decisions').mkdir(exist_ok=False);models={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};start=time.monotonic();paths=[];counts=collections.Counter();attempts=collections.Counter()
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        if time.monotonic()-start>=p['max_seconds']:break
        c=json.loads(line);s=models[c['model_id']];qs=c['positive_queries'];rows=[]
        if c['negative_refs']:choices=[('IMPOSSIBLE',None,c['negative_refs'])]
        elif c['positive_variants']:choices=[('POSSIBLE',dict(bindings=v['bindings']),v['source_refs']) for v in c['positive_variants']]
        else:choices=[('UNKNOWN_CENSORED',None,[])]
        for index,(status,w,refs) in enumerate(choices):
            premise=(refs[0]['experiment']+':'+refs[0]['source_id']) if refs else 'NO_COMPLETED_ORDINARY_PREMISE:'+c['question_id'];r=derive_extension(s,s,qs,qs,status,'ORDINARY','FORMAL_UD',premise,w);rows.append(dict(attempt_index=index,ordinary_status=status,source_refs=refs,ordinary_bindings=w['bindings'] if w else None,result=r));attempts[r['status']]+=1
        statuses={r['result']['status'] for r in rows};assert not {'POSSIBLE','IMPOSSIBLE'}<=statuses;status='POSSIBLE' if 'POSSIBLE' in statuses else 'IMPOSSIBLE' if 'IMPOSSIBLE' in statuses else 'NEEDS_SEARCH';path=out/'decisions'/(c['question_id']+'.json');dump(path,dict(question_id=c['question_id'],model_id=c['model_id'],derived_status=status,attempts=rows,no_fresh_solver_call=True,no_fresh_UD_answer_parsed=True));paths.append(path.as_posix());counts[status]+=1;dump(out/'progress.json',dict(processed=len(paths),registered=512,derived_question_counts=dict(counts),attempt_counts=dict(attempts),seconds=time.monotonic()-start))
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==512 else 'TIME_CENSORED',processed=len(paths),registered=512,derived_question_counts=dict(counts),attempt_counts=dict(attempts),decision_paths=paths,seconds=time.monotonic()-start,no_new_solver_or_native_data=True));print(dict(processed=len(paths),counts=dict(counts),attempts=dict(attempts)))

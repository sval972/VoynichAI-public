from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.conditional_option_table import build_table
for name in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E617_'+name+'.json')['bindings'])
check_guard('E617_CONDITIONAL_TABLE_PREPARATION');p=load('data/metadata/E617_preregistration.json');out=Path('results/E617/v1');(out/'decisions').mkdir(exist_ok=False);(out/'tables').mkdir();models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};start=time.monotonic();paths=[];counts=collections.Counter();tables=0
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line)
        if time.monotonic()-start>=p['max_seconds'] or Path(p['stop_marker']).exists():break
        branches=[]
        if not c['prefix_negative']:
            for index,key in enumerate(c['mandatory_query_keys']):
                tpaths=[];impossible=False;censored=False
                for g in p['group_order']:
                    remaining=p['max_seconds']-(time.monotonic()-start)
                    if remaining<=0 or Path(p['stop_marker']).exists():censored=True;break
                    t=build_table(models[c['model_id']],g,key,max_nodes=p['max_nodes'],max_keys=p['max_keys'],pair_seconds=p['pair_seconds'],table_seconds=min(p['table_seconds'],remaining),max_rows=p['max_rows']);path=out/'tables'/(c['question_id']+'_B'+str(index).zfill(2)+'_G'+str(g).zfill(2)+'.json');dump(path,dict(question_id=c['question_id'],branch_index=index,group_index=g,base_bindings=key,table=t));tpaths.append(path.as_posix());tables+=1
                    impossible=t['status']=='COMPLETE' and not t['rows'];censored|=t['status']!='COMPLETE';dump(out/'progress.json',dict(processed_cases=len(paths),tables=tables,current_question=c['question_id'],branch=index,group=g,seconds=time.monotonic()-start))
                    if impossible:break
                branches.append(dict(branch_index=index,status='IMPOSSIBLE' if impossible else 'OPEN' if not censored and len(tpaths)==18 else 'CENSORED',table_paths=tpaths))
        st='IMPOSSIBLE' if c['prefix_negative'] or len(branches)==len(c['mandatory_query_keys']) and all(b['status']=='IMPOSSIBLE' for b in branches) else 'OPEN' if any(b['status']=='OPEN' for b in branches) else 'CENSORED';path=out/'decisions'/(c['question_id']+'.json');dump(path,dict(question_id=c['question_id'],model_id=c['model_id'],status=st,prefix_negative=c['prefix_negative'],branches=branches,nonempty_separate_tables_not_a_positive_shared_key=True));paths.append(path.as_posix());counts[st]+=1;print(dict(question=c['question_id'],status=st,branches=len(branches),tables=tables,seconds=time.monotonic()-start),flush=True)
assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes'];dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if len(paths)==240 else 'TIME_CENSORED',processed=len(paths),registered=240,counts=dict(counts),tables=tables,decision_paths=paths,seconds=time.monotonic()-start,no_full_positive_from_tables=True))

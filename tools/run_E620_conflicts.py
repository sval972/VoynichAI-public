from pathlib import Path
import sys,gzip,json,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.deletion_conflict_core import shrink_conflict
from src.statistics.finite_support_table_decision import decide_tables
for name in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E620_'+name+'.json')['bindings'])
check_guard('E620_CONFLICT_PREPARATION');p=load('data/metadata/E620_preregistration.json');out=Path('results/E620/v1');(out/'calls').mkdir(exist_ok=False);(out/'decisions').mkdir();models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};start=time.monotonic();paths=[];calls=0;counts=collections.Counter();corecounts=collections.Counter()
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line);cache={};s=models[c['model_id']];bare={k:s[k] for k in ['unit_inventory','atom_alphabet','max_codeword_length']};factors={g['group_index']:g for g in c['factors']};directory=out/'calls'/c['case_id'];directory.mkdir();localpaths=[]
        def decide(ids):
            global calls
            sig=tuple(ids)
            if sig in cache:return dict(load(cache[sig])['result'],call_path=cache[sig],execution_reused=True)
            remaining=p['max_seconds']-(time.monotonic()-start)
            if remaining<=0 or Path(p['stop_marker']).exists():r=dict(status='UNKNOWN_CENSORED',witness=None,negative_certificate=None,stop_reason='PHASE_CAP_OR_STOP_BEFORE_SUBSET')
            else:r=decide_tables(**bare,groups=[factors[g]['rows'] for g in ids],base_bindings=c['base_bindings'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['question_seconds'],remaining))
            path=directory/('S'+str(len(cache)).zfill(3)+'.json');dump(path,dict(case_id=c['case_id'],question_id=c['question_id'],group_indices=ids,result=r));cache[sig]=path.as_posix();localpaths.append(path.as_posix());calls+=1;counts[r['status']]+=1;dump(out/'progress.json',dict(processed_branches=len(paths),calls=calls,counts=dict(counts),current_case=c['case_id'],seconds=time.monotonic()-start));return dict(r,call_path=path.as_posix(),execution_reused=False)
        prefix=decide(list(range(12)));orders={}
        for name,order in p['orders'].items():
            r=shrink_conflict(list(range(18)),order,decide,c['premise_id']);orders[name]=r;corecounts[r['irreducibility']]+=1;path=out/'decisions'/(c['case_id']+'_'+name+'.json');dump(path,dict(case_id=c['case_id'],question_id=c['question_id'],order=name,result=r));print(dict(case=c['case_id'],order=name,core=r['core_group_indices'],irreducibility=r['irreducibility']),flush=True)
        path=out/'decisions'/(c['case_id']+'.json');dump(path,dict(case_id=c['case_id'],question_id=c['question_id'],model_id=c['model_id'],prefix12=prefix,order_paths={name:(out/'decisions'/(c['case_id']+'_'+name+'.json')).as_posix() for name in orders},call_paths=localpaths));paths.append(path.as_posix())
dump(out/'summary.json',dict(status='COMPLETE_CONSIDERATION',branches=len(paths),registered_branches=10,orders=20,unique_subset_calls=calls,call_counts=dict(counts),core_classifications=dict(corecounts),decision_paths=paths,seconds=time.monotonic()-start,no_minimum_cardinality_claim_from_deletion_alone=True))

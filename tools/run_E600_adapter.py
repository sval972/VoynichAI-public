from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.positive_option_capacity_adapter import option_signature,reduce_options,transport_options
p=load('data/metadata/E600_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E600_input_freeze.json')['bindings']);check_guard('E600_OPTION_ADAPTER_PREPARATION');out=Path('results/E600/v1');start=time.monotonic();records=[];counts=collections.Counter()
with gzip.open(out/'controls.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line);a=option_signature(c['source_spec'],c['source_queries']);b=option_signature(c['target_spec'],c['target_queries']);assert a['payload']==b['payload'];reduction=reduce_options(c['target_spec'],c['target_queries']);assert reduction['status']=='EQUIVALENT_POSITIVE_OPTION_EXISTENCE';assert option_signature(reduction['auxiliary_model'],c['target_queries'])['payload']==b['payload'];status=c['source_result']['status'];assert status in ['POSSIBLE','IMPOSSIBLE'];certificate=transport_options(c['source_result']['witness'],c['source_spec'],c['target_spec'],c['source_queries']) if status=='POSSIBLE' else None;assert certificate is None or certificate['transported_queries']==c['target_queries'];records.append(dict(case_id=c['case_id'],source_query_id=c['source_query_id'],target_query_id=c['target_query_id'],status=status,signature=a['sha256'],reduction=reduction,target_certificate=certificate,declared_E598_source_proof_premise=True,no_new_solver_call=True));counts[status]+=1
        if len(records)%1000==0:dump(out/'progress.json',dict(processed=len(records),seconds=time.monotonic()-start))
assert time.monotonic()-start<=p['max_seconds'];savegz(out/'transferred_records.jsonl.gz',records);dump(out/'summary.json',dict(status='COMPLETE_PENDING_AUDIT',processed=len(records),counts=dict(counts),seconds=time.monotonic()-start,no_native_inference=True));print(dict(processed=len(records),counts=dict(counts)))

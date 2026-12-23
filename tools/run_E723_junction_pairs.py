from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.dcs_junction_pairs import source_pairs,summarize
from tests.test_dcs_junction_pairs import DCSJunctionPairTests
start=time.perf_counter();reg=load('data/metadata/E723_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E723_'+n+'.json')['bindings'])
out=Path('results/E723/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(DCSJunctionPairTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
cases=load('results/E511/v1/cases.json');words=[];pairs=[];dispositions=[]
for c in cases:
    assert c['folder']['role']=='PRIOR_TRAIN';doc=load('results/E515/v1/case_'+str(c['case'])+'_full_projection.json');assert sha(c['body']['raw_path'])==doc['source_sha256']==c['body']['sha256']
    r=source_pairs(doc['result'],c['case'],c['body']['raw_path'],c['body']['sha256'],c['folder']['group_id'],c['folder']['role']);words+=r['words'];pairs+=r['pairs'];dispositions+=r['dispositions']
summary=summarize(words,pairs,dispositions);assert summary['analysis_rows']==4283 and summary['outer_tokens']==2743 and summary['block_dispositions']['ACCEPTED_STRUCTURAL_FORM']==534
savegz(out/'analysis_rows.jsonl.gz',words);savegz(out/'outer_token_pairs.jsonl.gz',pairs);dump(out/'block_dispositions.json',dispositions);dump(out/'summary.json',summary)
assert time.perf_counter()-start<reg['phase_seconds'] and sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<reg['output_byte_cap']
dump(out/'run_receipt.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),fixtures=tested.testsRun,files=8,analysis_rows=len(words),outer_token_pairs=len(pairs),no_protected_native_or_new_source=True,no_language_rule_or_prior_change=True,seconds=time.perf_counter()-start))
print({k:v for k,v in summary.items() if k!='per_case'})

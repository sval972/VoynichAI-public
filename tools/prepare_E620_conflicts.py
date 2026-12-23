from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E620_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E619_output_freeze.json')['bindings']);prior_manifest=load('results/E619/report_artifact_manifest.json')['hashes'];out=Path('results/E620/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_deletion_conflict_core'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==6
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
sourcecases=read('results/E619/v1/cases.jsonl.gz');names={c['question_id']:c for c in read('results/E616/v1/cases.jsonl.gz')};records=[];evidence={};labels=['okaiin','otol','otaiin','okol','okaly','otaldy']+load('results/E609/v1/selection.json')['selected_words'];assert len(labels)==18
for c in sourcecases:
    if c['kind']!='NATIVE_FIXED_MAP' or c['prefix_negative']:continue
    for b in c['branches']:
        bp='results/E619/v1/branches/'+c['question_id']+'_B'+str(b['branch_index']).zfill(2)+'.json';op='results/E619/v1/independent_LIA/'+c['question_id']+'_B'+str(b['branch_index']).zfill(2)+'.json';assert load(bp)['result']['status']==load(op)['status']=='IMPOSSIBLE';evidence[bp]=sha(bp);evidence[op]=sha(op);assert evidence[bp]==prior_manifest[bp] and evidence[op]==prior_manifest[op];records.append(dict(case_id='C'+str(len(records)).zfill(3),question_id=c['question_id'],model_id=c['model_id'],branch_index=b['branch_index'],source_branch_path=bp,source_oracle_path=op,premise_id='E619_'+c['question_id']+'_B'+str(b['branch_index']),base_bindings=b['base_bindings'],factors=b['factors'],source=names[c['question_id']]['source'],direction=names[c['question_id']]['direction']))
assert len(records)==10 and len({c['question_id'] for c in records})==8;savegz(out/'cases.jsonl.gz',records);dump(out/'observation_labels.json',labels);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];target=Path('data/metadata/E620_input_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_native_conflict_subsets=True,bindings={x:sha(x) for x in paths},negative_premise_bindings=evidence,branches=10,questions=8,fixtures=6));print(dict(branches=10,questions=8,fixtures=6,exhaustive_checks=108))

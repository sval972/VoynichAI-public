from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E619_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E617_output_freeze.json')['bindings']);out=Path('results/E619/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_finite_support_table_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==14
with gzip.open('results/E617/v1/cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(x) for x in f]
records=[];branchcount=0;hashes={}
for c in cases:
    prior=load('results/E617/v1/decisions/'+c['question_id']+'.json');bs=[]
    for b in prior['branches']:
        assert b['status']=='OPEN' and len(b['table_paths'])==18;tables=[]
        for path in b['table_paths']:
            row=load(path);assert row['table']['status']=='COMPLETE';hashes[path]=sha(path);tables.append(dict(group_index=row['group_index'],source_path=path,source_sha256=hashes[path],rows=[x['bindings'] for x in row['table']['rows']]))
        bs.append(dict(branch_index=b['branch_index'],base_bindings=c['mandatory_query_keys'][b['branch_index']],factors=tables));branchcount+=1
    records.append(dict(question_id=c['question_id'],model_id=c['model_id'],old_question_id=c['old_question_id'],kind=c['kind'],prefix_negative=c['prefix_negative'],prefix_source=c['prefix_source'],branches=bs))
assert len(records)==240 and branchcount==26;savegz(out/'cases.jsonl.gz',records);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];target=Path('data/metadata/E619_input_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_native_table_decisions=True,bindings={x:sha(x) for x in paths},table_source_bindings=hashes,questions=240,branches=26,fixtures=14));print(dict(questions=240,branches=26,fixtures=14))

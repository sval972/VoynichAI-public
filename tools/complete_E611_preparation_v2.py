"""Finish receipt after checking preserved preparation; do not regenerate evidence."""
from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for name in ['E611_preregistration','E611_path_api_amendment_v2']:verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
out=Path('results/E611/v1');prep=load(out/'preparation_summary.json');assert prep['questions']==512 and prep['models']==272 and prep['classes']==256 and prep['fixtures']==40;assert 'Ran 40 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
with gzip.open(out/'prepared_cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(line) for line in f]
assert len(cases)==len({c['question_id'] for c in cases})==512
for family in ['ORDINARY','FORMAL_UD']:assert dict(collections.Counter(c['families'][family]['status'] for c in cases))==prep['derived_counts'][family]
classes=load(out/'ordinary_classes.json');assert len(classes)==256 and sorted(q for g in classes.values() for q in g['members'])==sorted(c['question_id'] for c in cases)
paths=[x.as_posix() for x in out.iterdir() if x.is_file()]+['data/metadata/E611_path_api_amendment_v2.json'];p=Path('data/metadata/E611_input_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_fresh_eighteen_group_search=True,prepared_data_from_preserved_first_attempt=True,bindings={x:sha(x) for x in paths}));print(dict(status='PATH_ONLY_RECEIPT_REPAIR_COMPLETE',preparation=prep))

from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR078_method_freeze.json')['bindings'])
assert not Path('data/metadata/LR078_unpadded_key_amendment_v2.json').exists()
source='tools/verify_LR078_review.py';new=Path(source).read_text(encoding='utf8')
for a,b,n in [("'method_freeze','output_freeze'","'method_v2_freeze','output_v2_freeze'",1),('LR078_LITERAL_METADATA_REVIEW','LR078_LITERAL_METADATA_REVIEW_V2',1),('results/LR078/v1','results/LR078/v2',3),(r'[A-Z]+#+:',r'[A-Z]+#*:',1),('fixtures=8','fixtures=9',1)]:
    assert new.count(a)==n;new=new.replace(a,b)
p=Path('tools/verify_LR078_review_v2.py');assert not p.exists();p.write_text(new,encoding='utf8')
paths=['src/corpus/openiti_version_metadata_blocks_v2.py','tests/test_openiti_version_metadata_blocks_v2.py','tools/run_LR078_review_v2.py',p.as_posix(),'tools/derive_LR078_unpadded_keys_v2.py','tools/finish_LR078_unpadded_derivation_v2b.py','logs/storage_resume_2026_10_03/LR078_LITERAL_METADATA_REVIEW_guard.json','logs/storage_resume_2026_10_03/LR078_LITERAL_METADATA_REVIEW.log','results/LR078/v1/fixtures.txt']
dump(Path('data/metadata/LR078_unpadded_key_amendment_v2.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_v2_actual_metadata_analysis=True,reason='Actual ANNOTATOR key has no trailing hash padding. V2 accepts zero or more hashes and adds a fixture. Initial derivation static path-count assertion expected4 source paths but actual3; earlier three derivatives were saved, no v2 analysis ran. This continuation supplies the auditor with the actual three path replacements. No source/field/value/claim criterion changed or HTTP repeated.',original_derivation_assertion=dict(source=source,pattern='results/LR078/v1',expected=4,actual=3),bindings={x:sha(x) for x in paths}))

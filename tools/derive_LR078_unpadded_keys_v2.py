from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR078_method_freeze.json')['bindings'])
g=load('logs/storage_resume_2026_10_03/LR078_LITERAL_METADATA_REVIEW_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
def derive(source,dest,replacements,prefix=''):
    old=Path(source).read_text(encoding='utf8');new=old
    for a,b,n in replacements:assert new.count(a)==n,(source,a,new.count(a));new=new.replace(a,b)
    p=Path(dest);assert not p.exists();p.write_text(prefix+new,encoding='utf8');return dest
paths=[]
paths.append(derive('src/corpus/openiti_version_metadata_blocks.py','src/corpus/openiti_version_metadata_blocks_v2.py',[(r'[A-Z]+#+:',r'[A-Z]+#*:',1)],'# V2 admits actual unpadded VERS keys as well as hash-padded keys.\n'))
test=derive('tests/test_openiti_version_metadata_blocks.py','tests/test_openiti_version_metadata_blocks_v2.py',[('src.corpus.openiti_version_metadata_blocks import','src.corpus.openiti_version_metadata_blocks_v2 import',1)])
with Path(test).open('a',encoding='utf8') as f:f.write("\nclass UnpaddedKeyTests(unittest.TestCase):\n    def test_unpadded_annotator_key_and_continuation(self):\n        b=b'90#VERS#ANNOTATOR: placeholder\\n    continued\\n90#VERS#ISSUES###: X';d=inspect_blocks(b);self.assertEqual(len(d['records']),2);self.assertEqual(d['records'][0]['key_literal'],'90#VERS#ANNOTATOR')\n")
paths.append(test)
paths.append(derive('tools/run_LR078_review.py','tools/run_LR078_review_v2.py',[
 ('openiti_version_metadata_blocks import','openiti_version_metadata_blocks_v2 import',1),('LR078_method_freeze','LR078_method_v2_freeze',1),('results/LR078/v1','results/LR078/v2',1),('tests.test_openiti_version_metadata_blocks','tests.test_openiti_version_metadata_blocks_v2',1),('tr.testsRun==8','tr.testsRun==9',1)]))
paths.append(derive('tools/verify_LR078_review.py','tools/verify_LR078_review_v2.py',[
 ("'method_freeze','output_freeze'","'method_v2_freeze','output_v2_freeze'",1),('LR078_LITERAL_METADATA_REVIEW','LR078_LITERAL_METADATA_REVIEW_V2',1),('results/LR078/v1','results/LR078/v2',4),(r'[A-Z]+#+:',r'[A-Z]+#*:',1),('fixtures=8','fixtures=9',1)]))
receipt=Path('data/metadata/LR078_unpadded_key_amendment_v2.json');assert not receipt.exists()
paths += ['tools/derive_LR078_unpadded_keys_v2.py','logs/storage_resume_2026_10_03/LR078_LITERAL_METADATA_REVIEW_guard.json','logs/storage_resume_2026_10_03/LR078_LITERAL_METADATA_REVIEW.log','results/LR078/v1/fixtures.txt']
dump(receipt,dict(utc=datetime.now(timezone.utc).isoformat(),before_v2_actual_metadata_analysis=True,reason='Original literal-block parser requires trailing hash padding; actual ANNOTATOR key fills its width and has no trailing hashes. Preserve original failure and bytes. V2 accepts zero or more padding hashes; adds explicit fixture. No field/value/source/claim criterion changed, no HTTP repeated.',bindings={x:sha(x) for x in paths}))

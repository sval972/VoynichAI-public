from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR081_preregistration.json')['bindings']);verify_bindings(load('data/metadata/LR081_review_output_freeze.json')['bindings']);rows=[load(p) for p in sorted(Path('results/LR081/v1/WEB').glob('*.json'))];assert len(rows)==5
opens=sum(len(x['args'].get('open',[]))+len(x['args'].get('click',[])) for x in rows);finds=sum(len(x['args'].get('find',[])) for x in rows);queries=sum(len(x['args'].get('search_query',[])) for x in rows);assert (opens,finds,queries)==(8,4,0)
alltext='\n'.join(x['result'] for x in rows);required=['2604.23683v2','German plaintext supervision','1,269','175','370','11.03','33.03','main_trocr.py','copiale_gt/train.gt','MIT','Cache miss','Timeout fetching','*tri..*','StreamingRowsError','FileNotFoundError','112c85e901e00fad434215664ab9aeb6a867a989','52.6 MB']
for token in required:assert token in alltext,token
dump(Path('results/LR081/v1/independent_receipt_audit.json'),dict(all_complete=True,web_calls=5,primary_opens_clicks=opens,finds=finds,queries=queries,repository_small_file_attempts=3,remaining_opens=0,remaining_finds=0,unused_optional_query_closed=True,small_file_attempts=['main_trocr.py(cache miss)','LICENSE(timeout)','train.gt(text representation)'],required_documentary_tokens_verified=required,not_original_source_file_byte_acquisition=True,no_image_request_or_code_execution=True));print(dict(all_complete=True,opens=opens,finds=finds))

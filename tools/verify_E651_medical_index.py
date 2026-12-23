from pathlib import Path
import sys,gzip,json,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E651_independent_index import verify_index
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze','source_code_freeze','source_output_freeze']:verify_bindings(load('data/metadata/E651_'+n+'.json')['bindings'])
check_guard('E651_EXTERNAL_MEDICAL_DEVELOPMENT_INDEX');start=time.monotonic();out=Path('results/E651/v1/SOURCE');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['halt'] is None
blob=Path(s['source_file']).read_bytes();assert blob[:s['body_start_byte']].endswith(b'#META#Header#End#')
def rows(path):
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
expected=verify_index(blob,rows(out/'all_spans.jsonl.gz'),s['body_start_byte']);words=expected.pop('word_types')
for got,wanted in zip(rows(out/'exact_development_word_types.jsonl.gz'),words,strict=True):assert got==wanted
assert s['word_type_count']==len(words)
codepoints=load(out/'codepoint_inventories.json')
for key in ['body_codepoints','word_codepoints']:assert codepoints[key]==expected.pop(key)
for key,value in expected.items():assert s[key]==value,(key,s[key],value)
role=load('data/metadata/E651_external_work_role.json');exposure=load('data/metadata/E651_source_index_exposure.json');assert s['role']==role['role']==exposure['role']=='EXTERNAL_DEVELOPMENT_ENTIRE_WORK' and not s['fitting_dictionary_changed'] and exposure['all_body_lexically_indexed']
assert time.monotonic()-start<1200
dump(out/'independent_source_index_audit.json',dict(status='pass_complete_byte_cover_typed_spans_and_literal_inventories',all_complete=True,source_sha256=s['source_sha256'],source_bytes=len(blob),spans=s['spans'],word_tokens=s['counts'].get('WORD',0),word_types=len(words),fixtures=16,qualification_cases=1000,role=s['role'],no_native_or_fitting_dictionary_change=True,no_index_producer_or_summary_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_SOURCE',spans=s['spans'],word_types=len(words)))

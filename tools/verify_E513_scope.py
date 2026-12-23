from pathlib import Path
import sys,gzip,json,hashlib,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E513_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E513_output_binding_v1.json')['bindings']);o=Path('results/E513/v1');r=[json.loads(line) for line in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines() if json.loads(line)['name']=='udhr-san.txt'][0];text=r['reference_decoding']['REFERENCE_TRAIN']['text'];record=load(o/'source_scope_and_markers.json');normalized=unicodedata.normalize('NFC',text).lower();runs=[];current=''
for c in normalized:
 cat=unicodedata.category(c)
 if cat[0]=='L' or cat[0]=='M' and current:current+=c
 elif current:runs.append(current);current=''
if current:runs.append(current)
assert runs==load('results/E494/v1/inputs.json')[0]['actual_plaintext'];assert [i for i,w in enumerate(runs) if w=='missing']==[500,521,540,679];assert hashlib.sha256(text.encode('utf8')).hexdigest()==record['TRAIN_text_sha256'];train=next(z for z in r['role_allocation']['roles'] if z['role']=='REFERENCE_TRAIN');assert record['byte_role_metadata']==r['role_allocation']['roles'] and record['closed_roles']==['CAL_CLOSED','FINAL_CLOSED']
positions=[];offset=0
while True:
 pos=text.find('missing',offset)
 if pos<0:break
 positions.append(pos);offset=pos+7
assert positions==[m['raw_character_start'] for m in record['markers']]
for m in record['markers']:
 a,b=m['raw_character_start'],m['raw_character_end'];assert text[a:b]=='missing';assert m['bracketed']==(text[max(0,a-1):a]=='[' and text[b:b+1]==']');assert m['TRAIN_relative_UTF8_byte_start']==len(text[:a].encode('utf8')) and m['source_payload_UTF8_byte_start']==train['start_byte']+len(text[:a].encode('utf8'))
dump(o/'independent_source_scope_audit.json',dict(status='pass',TRAIN_words=718,source_marker_words=4,source_positions_checked=True,TRAIN_hash_and_closed_role_policy_checked=True,original_archive_and_closed_values_not_read=True,no_old_representation_or_result_change=True))

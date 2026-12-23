from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E893_io as io
from tools.lookup_source_history import drive
original=io.read('results/E893/v1/independent_audit.json');assert original['P1']=='NOT_READY'and original['prediction_RAW4_MASKED4_all_unique_correct']is None;reg=io.read(io.REG);sources=[]
for role in ['producer','reference']:
 p=io.BASE+'/run/'+role+'.json';r=dict(label=role,path=p,**io.identity(io.local(p),4*2**20));assert r['SHA256']==original['bindings'][p];sources.append(r);drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=r['SHA256'],PDF_pages=None),'data/metadata/E894_'+role+'_source_history.json')
asset=next(a for a in reg['assets']if a['name']=='open_clip/bpe_simple_vocab_16e6.txt.gz');drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=asset['SHA256'],PDF_pages=None),'data/metadata/E894_BPE_source_history.json');io.write('data/metadata/E894_source_identities.json',dict(utc=io.now(),sources=sources,BPE_asset=asset,source_identity_preparation_only_no_new_receipt_field_interpretation=True))
assert 'tokenizer_BOS'not in reg;io.write('logs/E893_postclosure_config_key_observation_20261020.json',dict(utc=io.now(),configuration='data/metadata/E893_preregistration.json',configuration_SHA256=io.sha('data/metadata/E893_preregistration.json'),operational_query_keys=['tokenizer_BOS','tokenizer_EOS','tokenizer_context','source_byte_cap','new_output_cache_cap'],original_query_failed_at_first_key='tokenizer_BOS',no_configuration_values_emitted_by_that_query=True,observation_before_E894_registration=True,not_yet_proven_first_frozen_validator_failure=True,no_retained_worker_score_or_receipt_view=True));print('E894 identities/history prepared; pre-registration missing-BOS observation recorded explicitly')

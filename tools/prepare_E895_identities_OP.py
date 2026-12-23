from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E894_io as io
from tools.lookup_source_history import drive
a=io.read('results/E894/v1/independent_audit.json');assert a['prediction_missing_BOS_is_first_failure']is True and a['evaluation']['projection']['missing_static_tokenizer_keys']==['tokenizer_BOS','tokenizer_EOS'];prior=io.read(io.REG)
for s in prior['sources']:
 assert io.identity(io.local(s['path']),4*2**20)=={k:s[k]for k in ['bytes','SHA256']};drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=s['SHA256'],PDF_pages=None),'data/metadata/E895_'+s['label']+'_source_history.json')
b=prior['BPE_asset'];drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=b['SHA256'],PDF_pages=None),'data/metadata/E895_BPE_source_history.json');io.write('data/metadata/E895_source_identities.json',dict(utc=io.now(),sources=prior['sources'],BPE_asset=b,original_configuration_path=prior['original_configuration_path'],original_configuration_SHA256=prior['original_configuration_SHA256'],original_run_root=prior['original_run_root'],original_checker_path=prior['original_checker_path'],original_checker_SHA256=prior['original_checker_SHA256'],artifact_bindings=prior['artifact_bindings'],preparation_stat_hash_and_prior_projection_only_no_scores_or_BPE_semantic_parse=True));print('E895 exact retained-input identities/history prepared; no recognition scores interpreted')

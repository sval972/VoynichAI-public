from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.lookup_source_history import drive
assert not local('data/metadata/E916_preregistration.json').exists()
a=read('results/E915/v1/independent_audit.json');rows=[]
for role in ['producer','reference']:
 path='results/E915/v1/run/'+role+'.json';assert a['bindings'][path]==sha(path)
 history='data/metadata/E916_derived_'+role+'_history.json';h=drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=sha(path),PDF_pages=[]),history)
 rows.append(dict(role=role,path=path,bytes=local(path).stat().st_size,SHA256=sha(path),history_path=history,history_SHA256=sha(history),history_status=h['status']))
write('data/metadata/E916_separate_inputs_preparation.json',dict(utc=now(),inputs=rows,
 prospective_choice='New producer consumes old producer; new reference consumes old reference. Preserve separate metadata witnesses, not independent raw sources.',
 no_semantic_source_metadata_or_target_href_read=True,prior_E915_equal_metadata_premise_not_new_independent_identity_proof=True,
 both_from_same_HTML_SHA256='6ea49b6554f51bda8293192b1732277eb35ae13483c29b5a38bbdaa843f481c7',
 history_misses_not_firstuse_pristine_independence=True,no_network_or_HTML_reparse=True))
print('E916 separate source-witness hashes/sizes/history prepared without target selection.')

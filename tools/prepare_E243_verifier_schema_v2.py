from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
source=Path('tools/verify_E243_group_aware_batch.py').read_text(encoding='utf-8')
old="peer=messages[lookup[m['message_id'],'shuffled' if m['kind']=='natural' else 'natural']];assert {k:v for k,v in m.items() if k not in ('truth','kind')}=={k:v for k,v in peer.items() if k not in ('truth','kind')} and Counter(m['truth'])==Counter(peer['truth'])"
new="peer=messages[lookup[m['message_id'],'shuffled' if m['kind']=='natural' else 'natural']];check_pair(m,peer)"
assert source.count(old)==1
source=source.replace(old,new).replace("from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks", "from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks\nfrom tools.E243_pair_schema_audit import check_pair")
anchor="assert not (O/'validation.json').exists();q="
prefix="amend=load('data/metadata/E243_verifier_schema_amendment_v2.json')\nfor p,h in {**amend['code'],**amend['original_files'],amend['protocol']:amend['sha256']}.items():assert sha(p)==h\nassert not (O/'validation_v2.json').exists();q="
assert source.count(anchor)==1;source=source.replace(anchor,prefix)
source=source.replace("'tests.test_E243_group_batch_helpers'", "'tests.test_E243_group_batch_helpers','tests.test_E243_pair_schema_audit'").replace("'Ran 20 tests'", "'Ran 27 tests'")
source=source.replace("prior=prior_checks();dump(O/'validation.json'", "\nfor p,h in amend['original_files'].items():assert sha(p)==h\nprior=prior_checks();dump(O/'validation_v2.json'")
source=source.replace("fixtures=20,production_selector", "fixtures=27,optional_shuffle_provenance_hashes_verified=True,original_outputs_and_failure_preserved=True,production_selector")
target=Path('tools/verify_E243_group_aware_batch_v2.py');assert not target.exists();target.write_text(source,encoding='utf-8')
print({'status':'prepared','target':target.as_posix()})

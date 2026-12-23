from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR013/v1');r=load('data/metadata/LR013_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
ret=load('data/metadata/LR013_source_retention.json');total=0
for z in ret['retained']:
 assert sha(z['path'])==z['sha256'];s=load(z['path']);chunks=[]
 for p,h in sorted(z['chunks'].items()):assert sha(p)==h;chunks.append(load(p))
 assert ''.join(chunks)==s and len(s)==z['characters'];total+=len(s)
assert total==ret['total_characters']==67393
anchors=load(O/'method_anchors.json');assert len(anchors)==11
for z in anchors:assert sha(z['source'])==z['source_sha256'] and load(z['source'])[z['start']:z['end']]==z['phrase']
i=load(O/'identity_and_scope.json');s=load('data/metadata/LR013_search1.json');assert i['author'] in s and i['title'] in s and i['DOI'] in s and 'Published online: 07 Sep 2026' in s
access=load('data/metadata/LR013_access2.json')+load('data/metadata/LR013_access3.json');assert 'Internal Error' in access and 'not accessible via this tool' in access
assert i['empirical_numbers_estimators_comparators_preprocessing_splits_data_code_unexamined'];e=load('data/metadata/LR013_documentary_exposure.json');assert e['role']=='DOCUMENTARY_PUBLIC_DISCOVERY' and e['no_new_native_text_or_closedfile']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),raw_tool_strings=3,characters_exact=67393,anchors_exact=11,source_identity_and_abstract_scope=True,full_methods_code_data_not_verified=True,unrelated_results_excluded=True,documentary_exposure=True,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))
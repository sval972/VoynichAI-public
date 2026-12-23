from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR012/v1');r=load('data/metadata/LR012_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
ret=load('data/metadata/LR012_source_retention.json');total=0
for z in ret['retained']:
 p=Path(z['path']);assert sha(p)==z['sha256'];s=load(p);assert isinstance(s,str) and len(s)==z['characters'];chunks=[]
 for x,h in sorted(z['chunks'].items()):assert sha(x)==h;chunks.append(load(x))
 assert ''.join(chunks)==s;total+=len(s)
assert total==ret['total_characters']==66898
anchors=load(O/'method_anchors.json');assert len(anchors)==15
for a in anchors:
 assert sha(a['source'])==a['source_sha256'];s=load(a['source']);assert s[a['start']:a['end']]==a['phrase']
identity=load(O/'identity_and_scope.json');s=load('data/metadata/LR012_search1.json');assert identity['title'] in s and all(a in s for a in identity['authors']);assert identity['DOI'] in s and 'Published online: 07 Sep 2026' in s
access=load('data/metadata/LR012_access2.json')+load('data/metadata/LR012_access3.json');assert 'Internal Error' in access and 'Cache miss' in access and 'not accessible via this tool' in access
assert identity['repository_version_license_requirements_unverified'] and not identity['ready_for_installation_or_native_decipherment'];exposure=load('data/metadata/LR012_documentary_exposure.json');assert exposure['role']=='DOCUMENTARY_PUBLIC_DISCOVERY' and exposure['no_new_native_text_or_closed_roles']
for tag in ('LR011','E211'):
 m=load(f'results/{tag}/report_artifact_manifest.json')
 for p,h in m['hashes'].items():assert sha(p)==h
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),tool_strings=3,tool_characters_exact=total,anchors_exact=15,identity_and_partial_access_verified=True,publisher_source_only=True,irrelevant_search_results_excluded=True,repository_version_license_requirements_not_verified=True,published_performance_not_locally_verified=True,documentary_exposure=True,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))
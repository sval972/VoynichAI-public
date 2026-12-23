from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import write,sha,now
names=['E885_io.py','E885_transport.py','E885_acquire.py','E885_reference.py','E885_fixtures.py','E885_worker.py','E885_verify.py','E885_reader.py','run_E885.py','run_E885_final.py','prepare_E885_reading.py','record_E885_reading.py','issue_E885_launch_permit.py','audit_E885.py','qualify_E885.py','qualify_E885_release.py','E885_preflight.py','prepare_E885_parents_OP.py','qualify_E885_preflight.py','freeze_E885.py','close_E885.py']
rows=[]
for name in names:
 old='tools/'+name;new=old.replace('E885','E887');s=(R/old).read_text(encoding='utf8').replace('E885','E887')
 if name=='E885_fixtures.py':
  s=s.replace("['redirect','bad_host','cycle','redirect_limit']","['redirect','new_host_redirect','bad_host','cycle','redirect_limit']").replace("if variant=='redirect' else 'https://SYNTHETIC.invalid/weight'", "if variant=='redirect' else 'https://us.aws.cdn.hf.co/SYNTHETIC_WEIGHT?SYNTHETIC_SIGNED_VALUE=not_a_credential' if variant=='new_host_redirect' else 'https://SYNTHETIC.invalid/weight'")
 if name=='freeze_E885.py':
  s=s.replace("('release','qualification_release.json')","('release','qualification_release.json'),('host','qualification_host.json')").replace("'OP_E887_closure_support_v1'","'E887_host_qualification_v1'").replace("prior=io.read('data/metadata/E884_code_freeze.json')","prior=io.read('data/metadata/E885_code_freeze.json')")
 if name=='close_E885.py':
  s=s.replace('185closed scopes/15originalP0partials','187closed scopes/15originalP0partials').replace('/185closed15P0partials','/187closed15P0partials').replace("replace('184 closed scopes;','185 closed scopes;'","replace('186 closed scopes;','187 closed scopes;'").replace('closed_scopes=185','closed_scopes=187')
  s=s.replace('**Question.** Can we obtain the exact model file declared by the source we','**Question.** Can the new one-host transport configuration obtain the exact model file declared by the source we')
  at=s.index('E884\'s original prelaunch parent failure')
  s=s[:at]+"E886identifiedliteralus.aws.cdn.hf.co as the sole failed URL predicate in\nE885. This NEW configuration adds only that exact hostname prospectively;\nE885NOT_READY remains frozen, no wildcard or old signedURL replay. Fresh host\nqualification{freeze['qualification_counts']['host']}cases includes exact-newhost\nsynthetic redirect/nativehash and old-policy refusal. No other transport gate\nchanged.\n\n"+s[at:]
 ast.parse(s);(R/new).open('x',encoding='utf8').write(s);rows.append(dict(source=old,source_SHA256=sha(old),destination=new,initial_SHA256=sha(new),prospective_scope_and_declared_singlehost_configuration=True))
write('data/metadata/E887_support_creation_manifest.json',dict(utc=now(),source_editions=rows,before_qualification_parent_preparation_or_requests=True,old_E885_frozen_files_unchanged=True));print(json.dumps(dict(created=len(rows))))

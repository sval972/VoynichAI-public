from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert read('data/metadata/E931_preregistration.json')['before_implementation_or_search']
names=['E925_clock.py','authorize_E925_call.py','issue_E925_launch_permit.py','prepare_E925_reading.py','record_E925_reading.py','E925_worker.py','E925_io.py','E925_driver.py','E925_contract.py','E925_reference.py','final_E925.py','freeze_E925.py']
for name in names:
 s=local('tools/'+name).read_text(encoding='utf8').replace('E925','E931')
 if name=='E925_contract.py':
  start=s.index('PATTERN=');end=s.index('\n',start)
  s=s[:start]+'''PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https://catalogue\\.bnf\\.fr/ark:/12148/cb[A-Za-z0-9]{1,64}(?:/PUBLIC)?/?(?=$|[\\s"\\x27()\\[\\]{}<>`,])')'''+s[end:]
  old="        if not re.fullmatch(r'article/10[.]1007/[A-Za-z0-9][A-Za-z0-9._-]*',url.split('/',3)[3]):continue\n";assert old in s;s=s.replace(old,'')
 if name=='E925_reference.py':
  s=s.replace("paths=alpha|set('._~/-')","paths=alpha|set('._~/-:')")
  s=s.replace("starts=[n for n in [window.find('http://',cursor),window.find('https://',cursor)]if n>=0]","starts=[n for n in [window.find('https://',cursor)]if n>=0]")
  s=s.replace("'link.springer.com'","'catalogue.bnf.fr'")
  old="path=window[start:end];prefix='article/10.1007/';suffix=path[len(prefix):]\n  if not path.startswith(prefix)or not suffix or suffix[0]not in alpha or any(c not in alpha|set('._-')for c in suffix):continue"
  new="path=window[start:end];prefix='ark:/12148/cb'\n  if not path.startswith(prefix):continue\n  suffix=path[len(prefix):]\n  if suffix.endswith('/'):suffix=suffix[:-1]\n  if suffix.endswith('/PUBLIC'):suffix=suffix[:-7]\n  if not 1<=len(suffix)<=64 or any(c not in alpha for c in suffix):continue"
  assert old in s;s=s.replace(old,new)
 if name=='freeze_E925.py':
  s=s.replace('OP_E931_publisher_preparation_v1','OP_E931_catalogue_preparation_v1').replace("len(q['injected_real_owned_actor_partial_controls'])==3","len(q['injected_real_owned_actor_partial_controls'])==6")
 s=s.replace('candidate_is_literal_locator_not_verified_provider_or_annotations','candidate_is_literal_locator_not_verified_provider_work_or_mechanism')
 ast.parse(s);local('tools/'+name.replace('E925','E931')).open('xb').write(s.encode('utf8'))
s=local('data/metadata/E925_capture_code.js.txt').read_text(encoding='utf8').replace('E925','E931')
start=s.index('const args=');end=s.index(';',start)
s=s[:start]+'const args='+json.dumps(read('data/metadata/E931_tool_plan.json')['calls'][0],ensure_ascii=True,separators=(',',':'))+s[end:]
local('data/metadata/E931_capture_code.js.txt').open('xb').write(s.encode())
write('data/metadata/E931_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_exact_query_and_HTTPS_catalogue_ARK_literal_predicate=True,no_old_source_window_or_tail_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+n for n in names]+['data/metadata/E925_capture_code.js.txt']}))
print('E931 separate catalogue locator/capture/driver versions created; no source search/read.')

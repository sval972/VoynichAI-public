"""Prospective publisher versions from qualified algorithms, no source re-read."""
from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read,write,sha,now
assert read('data/metadata/E925_preregistration.json')['before_implementation_or_search']
names=['E920_clock.py','authorize_E920_call.py','issue_E920_launch_permit.py','prepare_E920_reading.py','record_E920_reading.py','E920_worker.py','E920_io.py','E920_driver.py','E920_contract.py','E920_reference.py','final_E920.py','freeze_E920.py']
for name in names:
 s=local('tools/'+name).read_text(encoding='utf8').replace('E920','E925')
 if name=='E920_contract.py':
  s=s.replace(r'vc\.ee\.duth\.gr',r'link\.springer\.com')
  s=s.replace("if 'dibco'not in url.split('/',3)[3].lower():continue","if not re.fullmatch(r'article/10[.]1007/[A-Za-z0-9][A-Za-z0-9._-]*',url.split('/',3)[3]):continue")
 if name=='E920_reference.py':
  s=s.replace("'vc.ee.duth.gr'","'link.springer.com'")
  s=s.replace("if 'dibco'not in window[start:end].lower():continue","path=window[start:end];prefix='article/10.1007/';suffix=path[len(prefix):]\n  if not path.startswith(prefix)or not suffix or suffix[0]not in alpha or any(c not in alpha|set('._-')for c in suffix):continue")
 if name=='freeze_E920.py':s=s.replace('OP_E925_binarization_preparation_v1','OP_E925_publisher_preparation_v1')
 ast.parse(s)
 with local('tools/'+name.replace('E920','E925')).open('xb')as f:f.write(s.encode('utf8'))
s=local('data/metadata/E920_capture_code.js.txt').read_text(encoding='utf8').replace('E920','E925')
old='const args={search_query:[{q:"site:vc.ee.duth.gr DIBCO ground truth training handwritten",domains:["vc.ee.duth.gr"]}],response_length:"short"};'
assert old in s
s=s.replace(old,'const args='+json.dumps(read('data/metadata/E925_tool_plan.json')['calls'][0],ensure_ascii=True,separators=(',',':'))+';')
with local('data/metadata/E925_capture_code.js.txt').open('xb')as f:f.write(s.encode('utf8'))
write('data/metadata/E925_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_exact_query_and_static_publisher_article_predicate=True,no_old_source_body_window_or_tail_read=True,old_code_bindings={p:sha(p)for p in ['tools/'+n for n in names]+['data/metadata/E920_capture_code.js.txt']}))
print('E925 separate prospective publisher locator/capture/driver versions created; no search/source read.')

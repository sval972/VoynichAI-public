from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E972_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E963_clock.py','authorize_E963_call.py','issue_E963_launch_permit.py','prepare_E963_reading.py','record_E963_reading.py','E963_worker.py','E963_io.py','E963_driver.py','E963_contract.py','E963_reference.py','final_E963.py','E963_actual_driver_entry.py','qualify_E963_outer.py','freeze_E963.py','build_E963_OP.py','prepare_E963_stage_manifest_OP.py','E963_outcome.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E963','E972')
 if name=='E963_io.py':s=s.replace('def verify():\n','def verify():\n for oldscope in ["E967","E968"]:\n  a=read("data/metadata/"+oldscope+"_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])\n')
 if name=='build_E963_OP.py':s=s.replace('"Selenus" "Cryptomenytices"','"Maximilian II" "cipher" "key"').replace('e-rara.ch','de-crypt.org')
 if name=='freeze_E963.py':
  s=s.replace('close_web_locator_scope_OP_v6.py','close_web_locator_scope_OP_v7.py');needle='for p in paths:\n';assert needle in s;s=s.replace(needle,"payload=b''.join(p.encode()+b'\\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout\n"+needle)
 if name=='E963_contract.py':
  line=next(x for x in s.splitlines()if x.startswith('PATTERN='));s=s.replace(line,"PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https://de-crypt\\.org/[A-Za-z0-9][A-Za-z0-9_/-]{0,239}(?=$|[\\s\"\\x27()\\[\\]{}<>`,])')")
 if name=='E963_reference.py':
  begin=s.index(' window=text[:8000]');end=s.index(' if len(occ)>20',begin)
  s=s[:begin]+''' window=text[:8000];tail=len(text)-len(window);alpha=set(string.ascii_letters+string.digits)
 paths=alpha|set('_/-');before=alpha|set('_:/@?&#=.-');delimiters=set('"\\x27()[]{}<>`,');cursor=0;occ=[];unique=[];prefix='https://de-crypt.org/'
 while True:
  first=window.find(prefix,cursor)
  if first<0:break
  cursor=first+1
  if first and window[first-1]in before:continue
  start=first+len(prefix)
  if start>=len(window)or window[start]not in alpha:continue
  end=start
  while end<len(window)and window[end]in paths:end+=1
  if end-start>240 or(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
  uri=window[first:end];occ.append(dict(start=first,end=end,URL=uri,eligible=True,reason='LITERAL_LEAD_ONLY'))
  if uri not in unique:unique.append(uri)
'''+s[end:]
 ast.parse(s);(R/'tools'/name.replace('E963','E972')).open('xb').write(s.encode())
s=(R/'tools/close_web_locator_scope_OP_v6.py').read_bytes().decode().replace('close_web_locator_scope_OP_v6.py','close_web_locator_scope_OP_v7.py');s=s.replace("if scope=='E961':\n from tools.E961_outcome import checked_projection","if scope in ['E961','E972']:\n checked_projection=importlib.import_module('tools.'+scope+'_outcome').checked_projection");s=s.replace("['E953','E956','E958','E961','E963']","['E953','E956','E958','E961','E963','E972']");ast.parse(s);(R/'tools/close_web_locator_scope_OP_v7.py').open('xb').write(s.encode());(R/'tools/close_E972.py').open('xb').write(b"from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v7.py','E972'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
s=(R/'data/metadata/E963_capture_code.js.txt').read_bytes().decode().replace('E963','E972');start=s.index('const args=');end=s.index(';',start);s=s[:start]+'const args='+json.dumps(read('data/metadata/E972_tool_plan.json')['calls'][0],separators=(',',':'))+s[end:];(R/'data/metadata/E972_capture_code.js.txt').open('xb').write(s.encode());write('data/metadata/E972_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},new_DECRYPT_path_grammar_regex_vs_manual=True,new_documented_artifact_query=True,original_closers_and_source_failures_preserved=True,no_source_or_native_request=True));print('E972 exact query and new strict proposed-path scanner prepared, no search.')

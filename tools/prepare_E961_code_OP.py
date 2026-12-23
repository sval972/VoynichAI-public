from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E961_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
names=['E958_clock.py','authorize_E958_call.py','issue_E958_launch_permit.py','prepare_E958_reading.py','record_E958_reading.py','E958_worker.py','E958_io.py','E958_driver.py','final_E958.py','E958_actual_driver_entry.py','qualify_E958_outer.py','freeze_E958.py','prepare_E958_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_text('utf8').replace('E958','E961')
 if name=='qualify_E958_outer.py':s=s.replace('https://www.e-rara.ch/zut/content/titleinfo/12345','https://gallica.bnf.fr/ark:/12148/bpt6k12345/f1.item')
 if name=='freeze_E958.py':s=s.replace('close_web_locator_scope_OP_v4.py','close_web_locator_scope_OP_v5.py')
 ast.parse(s);(R/'tools'/name.replace('E958','E961')).open('x',encoding='utf8').write(s)
pattern=r'(?<![A-Za-z0-9_:/@?&#=.-])https://gallica\.bnf\.fr/(?:view3if/ga/)?ark:/12148/[A-Za-z0-9]{1,64}(?:\.item|/f[0-9]{1,6}(?:\.(?:item|image))?)?(?=$|[\s"\x27()\[\]{}<>`,])'
s=(R/'tools/E946_contract.py').read_text('utf8');a=s.index('PATTERN=');b=s.index('\n',a);s=s[:a]+'PATTERN=re.compile('+repr(pattern)+')'+s[b:];ast.parse(s);(R/'tools/E961_contract.py').open('x',encoding='utf8').write(s)
s=(R/'tools/E946_reference.py').read_text('utf8');a=s.index(' window=text[:8000]');b=s.index(' return dict(',a)
manual=''' window=text[:8000];tail=len(text)-len(window);letters=set(string.ascii_letters+string.digits);before=letters|set('_:/@?&#=.-');paths=letters|set('.:/');delimiters=set('"\\x27()[]{}<>`,');cursor=0;occ=[];unique=[]
 while True:
  first=window.find('https://',cursor)
  if first<0:break
  cursor=first+1
  if first and window[first-1]in before:continue
  prefix='https://gallica.bnf.fr/'
  if not window.startswith(prefix,first):continue
  start=first+len(prefix);end=start
  while end<len(window)and window[end]in paths:end+=1
  if(end<len(window)and not(window[end].isspace()or window[end]in delimiters))or(end==len(window)and tail):continue
  path=window[start:end]
  if path.startswith('view3if/ga/'):path=path[len('view3if/ga/'):]
  if not path.startswith('ark:/12148/'):continue
  body=path[len('ark:/12148/'):];n=0
  while n<len(body)and body[n]in letters:n+=1
  if not 1<=n<=64:continue
  suffix=body[n:]
  if suffix not in ['', '.item']:
   if not suffix.startswith('/f'):continue
   rest=suffix[2:];k=0
   while k<len(rest)and rest[k]in string.digits:k+=1
   if not 1<=k<=6 or rest[k:]not in ['', '.item', '.image']:continue
  uri=window[first:end];occ.append(dict(start=first,end=end,URL=uri,eligible=True,reason='LITERAL_LEAD_ONLY'))
  if uri not in unique:unique.append(uri)
 if len(occ)>20 or len(unique)>5:raise ValueError('candidate cap')
'''
s=s[:a]+manual+s[b:];ast.parse(s);(R/'tools/E961_reference.py').open('x',encoding='utf8').write(s)
s=(R/'tools/build_E958_OP.py').read_text('utf8').replace('E958','E961').replace('before_implementation_or_search','before_implementation_or_query').replace("q='\"Bacon\" \"De augmentis\"',domains=['e-rara.ch']","q='\"Porta\" \"furtivis\"',domains=['gallica.bnf.fr']");assert 'Bacon'not in s;ast.parse(s);(R/'tools/build_E961_OP.py').open('x',encoding='utf8').write(s)
s=(R/'tools/close_web_locator_scope_OP_v4.py').read_text('utf8').replace("['E953','E956','E958']","['E953','E956','E958','E961']").replace('close_web_locator_scope_OP_v4.py','close_web_locator_scope_OP_v5.py')
old="assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']in ['CANDIDATE_LITERAL_URL_ONLY','NO_CANDIDATE_IN_REGISTERED_WINDOW']and a['all_owned_children_ended']and p==reference.project(io.read(root+'/raw/0.json'),call)"
new="""if scope=='E961':
 from tools.E961_outcome import checked_projection
 p=checked_projection(a,io.read(root+'/raw/0.json'),call)
else:
 assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']in ['CANDIDATE_LITERAL_URL_ONLY','NO_CANDIDATE_IN_REGISTERED_WINDOW']and a['all_owned_children_ended']and p==reference.project(io.read(root+'/raw/0.json'),call)"""
assert old in s;s=s.replace(old,new);ast.parse(s);(R/'tools/close_web_locator_scope_OP_v5.py').open('x',encoding='utf8').write(s)
(R/'tools/close_E961.py').open('x',encoding='utf8').write("from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v5.py','E961'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
s=(R/'data/metadata/E958_capture_code.js.txt').read_text('utf8').replace('E958','E961');a=s.index('const args=');b=s.index(';',a);s=s[:a]+'const args='+json.dumps(read('data/metadata/E961_tool_plan.json')['calls'][0],separators=(',',':'))+s[b:];(R/'data/metadata/E961_capture_code.js.txt').open('x',encoding='utf8').write(s)
write('data/metadata/E961_version_lineage.json',dict(utc=now(),old_versions_preserved=True,new_Gallica_grammar_regex_and_manual_scanner=True,unchanged_owned_controller_and_immutable_config_framework=True,E961_only_closure_support_for_refusal_or_raised_unassessed=True,source_exposure_addendum_authoritative=True,template_bindings={f'tools/{n}':sha(f'tools/{n}')for n in names+['E946_contract.py','E946_reference.py','build_E958_OP.py','close_web_locator_scope_OP_v4.py']},no_query_or_source_page=True));print('E961 new literal grammar and preserved full-process templates prepared; no query.')

from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E937_preregistration.json');lineage={}
for source in r['template_paths']:
 assert sha(source)==r['bindings'][source];dest=source.replace('E921','E937');s=(R/source).read_text('utf8').replace('E921','E937').replace('2019','2016')
 if source=='tools/E921_seed.py':s="URL='https://vc.ee.duth.gr/h-dibco2016/'\nCAP=2*2**20\n"
 if source=='tools/E921_claims.py':
  assert s.count("x['abstraction']!='UNKNOWN'")==1;s=s.replace("x['abstraction']!='UNKNOWN'","x['abstraction']=='INK_PIXELS'")
 if source=='tools/E921_claims_reference.py':
  assert s.count("a!='UNKNOWN'")==1;s=s.replace("a!='UNKNOWN'","a=='INK_PIXELS'")
 ast.parse(s);(R/dest).open('x',encoding='utf8').write(s);lineage[source]=dict(source_SHA256=sha(source),new_path=dest,new_initial_SHA256=sha(dest))
write('data/metadata/E937_implementation_lineage.json',dict(utc=now(),lineage=lineage,old_E921_files_unchanged=True,new_selected_year2016=True,new_URL=r['URL'],primary_INK_PIXELS_only=True,all_new_files_require_fresh_qualification=True,no_network_or_source_body_read=True))
print('E937 newimplementation copies created; old2019code/results unchanged/no request.')

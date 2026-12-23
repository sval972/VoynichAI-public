from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/E939_preregistration.json');lineage={}
for source in r['template_paths']:
 assert sha(source)==r['bindings'][source];dest=source.replace('E928','E939');s=(R/source).read_text('utf8').replace('E928','E939')
 if source=='tools/E928_io.py':
  old=next(line for line in s.splitlines()if line.startswith('URL='));s=s.replace(old,'URL='+repr(r['URL'])+';CAP=512*1024',1)
  old=next(line for line in s.splitlines()if line.startswith('TITLE='));s=s.replace(old,'TITLE='+repr(r['query_title_key']),1)
 ast.parse(s);(R/dest).open('x',encoding='utf8').write(s);lineage[source]=dict(source_SHA256=sha(source),new_path=dest,new_initial_SHA256=sha(dest))
write('data/metadata/E939_implementation_lineage.json',dict(utc=now(),lineage=lineage,old_E928_files_unchanged=True,new_exact_URL=r['URL'],new_query_key=r['query_title_key'],old_sources_not_retried=True,all_new_implementation_requires_qualification=True,no_actual_request=True));print('E939 NEWmetadata request/header/driver copies created; oldsource immutable/no request.')

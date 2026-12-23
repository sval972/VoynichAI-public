from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
p=read('data/metadata/E940_preregistration.json')
for path in p['template_paths']:
 assert sha(path)==p['bindings'][path]
 text=(R/path).read_text('utf8').replace('E939','E940');dest=path.replace('E939','E940')
 if path.endswith('E939_io.py'):
  old="https://api.crossref.org/works?query.title=Icfhr2016+handwritten+document+image+binarization+contest+%28h-dibco+2016%29&rows=1";assert old in text;text=text.replace(old,p['URL'])
 ast.parse(text);(R/dest).open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E940_template_derivation.json',dict(utc=now(),source_paths=p['template_paths'],source_hashes={x:sha(x)for x in p['template_paths']},unchanged_request_header_driver_contract=True,new_metadata_schema_in_separate_A_B_files=True,no_network=True))
print('E940 templates copied prospectively; no source request.')

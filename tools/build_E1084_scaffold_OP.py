from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(path,text):
    with(R/path).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for name in ['io','driver','worker']:
    text=(R/('tools/E1068_'+name+'.py')).read_text().replace('E1068','E1084')
    if name=='io':
        a=text.index('def runtime():');b=text.index('def env():',a)
        text=text[:a]+'''def runtime():
 from tools.E1067_io import runtime as network
 import html,html.parser,html.entities,_markupbase
 paths={x['path']for x in network()}|{m.__file__.replace(chr(92),'/')for m in [html,html.parser,html.entities,_markupbase]}
 return[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(paths)]

'''+text[b:]
        text=text.replace('assert no_partial_backfill()',"assert no_partial_backfill()\n from tools.E1074_partial_preservation import check\n assert check()")
        text=text.replace('image_pixels_and_services_unopened=True','index_only=True,relative_references_unresolved=True,document_unopened=True')
        text=text.replace('EXACT RESOURCE / COMPLETE MANIFEST METADATA ONLY.','EXACT INDEX / LITERAL HREF METADATA ONLY.').replace('No image, physical reading, historical truth or Voynich meaning established.','No rules-document reading, diagram, encoder or Voynich meaning established.')
    put('tools/E1084_'+name+'.py',text)
text=(R/'tools/E1067_transport.py').read_text();old='application/(?:json|ld'+chr(92)+'+json)';assert old in text;text=text.replace(old,'text/html').replace('(utf-8|utf8)','(utf-8)');put('tools/E1084_transport.py',text)
for name in ['context','acquisition_check','lifecycle']:
    text=(R/('tools/E1067_'+name+'.py')).read_text().replace('E1067','E1084')
    if name=='acquisition_check':text=text.replace("in ['utf-8','utf8']","in ['utf-8']")
    if name=='lifecycle':
        text=text.replace("q=io.read('data/metadata/E1084_qualification.json')", "from tools.E1084_preflight import validate\n    assert validate()\n    q=io.read('data/metadata/E1084_qualification.json')")
        text=text.replace("paths.update(['tools/E896_common.py'", "paths.update(['tools/E1067_io.py','tools/E1074_partial_preservation.py','tools/E896_common.py'")
        text=text.replace('metadata/input/context','static-anchor/input/context').replace('metadata GET','index HTML GET').replace('no parsing or images','no parsing or document followup').replace('manifest metadata summary','known-entry literal href metadata summary').replace('no source request.','no source request.')
    put('tools/E1084_'+name+'.py',text)
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    put('tools/run_E1084_'+name+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1084_lifecycle import "+method+'\n'+method+'()\n')
for p in(R/'tools').glob('*E1084*.py'):ast.parse(p.read_text())
print('E1084 fresh UTF8 HTML transport/static-ledger/process lifecycle scaffold created; syntax checked, zero GETs or index parses.')

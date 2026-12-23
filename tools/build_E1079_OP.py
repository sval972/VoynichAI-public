from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(name,text):
    with(R/name).open('x',encoding='utf8',newline='\n')as f:f.write(text)
for stem in ['io','driver','worker','acquisition_check','lifecycle']:
    text=(R/('tools/E1067_'+stem+'.py')).read_text().replace('E1067','E1079')
    if stem=='io':text=text.replace('assert no_partial_backfill()',"assert no_partial_backfill();from tools.E1074_partial_preservation import check;assert check()")
    if stem=='lifecycle':text=text.replace("'tools/OP012_io.py'","'tools/OP012_io.py','tools/E1074_partial_preservation.py'")
    ast.parse(text);put('tools/E1079_'+stem+'.py',text)
put('tools/E1079_transport.py','from tools.E1067_transport import *\n')
put('tools/E1079_context.py','from tools.E1067_context import validate_capture\n')
text=(R/'tools/E1067_projection_A.py').read_text().replace('21164','10037');needle='10037(?![0-9])';assert text.count(needle)==1;text=text.replace(needle,'10037(?![A-Za-z0-9])')
needle="primary=marker,summary=summary";assert text.count(needle)==1;text=text.replace(needle,"primary=(marker if rootid==s['url']else False),summary=summary");put('tools/E1079_projection_A.py',text)
text=(R/'tools/E1067_projection_B.py').read_text().replace('21164','10037');needle="(end==len(t)or t[end]not in digits)";assert text.count(needle)==1;text=text.replace(needle,"(end==len(t)or t[end]not in alnum)")
needle="primary=marker,summary=summary";assert text.count(needle)==1;text=text.replace(needle,"primary=(marker if root==s['url']else False),summary=summary");put('tools/E1079_projection_B.py',text)
text=(R/'tools/qualify_E1067.py').read_text().replace('E1067','E1079').replace('21164','10037');text=text.replace("'https://owned.invalid/manifest'","s['url']").replace("('Add MS 10037x',True)","('Add MS 10037x',False)")
needle="    obj=manifest(v);del obj['label'];";assert text.count(needle)==1;text=text.replace(needle,"    wrong=manifest(v);wrong['@id'if v==2 else'id']=s['url']+'MISMATCH';test(wrong,primary=False);del wrong['label'];test(wrong,primary=False)\n"+needle)
needle='paths=[p.relative_to(R).as_posix()';assert text.count(needle)==1;text=text.replace(needle,"from tools.E1079_parameter_origin import qualify_and_record\nchecks+=qualify_and_record()\n"+needle);put('tools/qualify_E1079.py',text)
for source in ['tools/prepare_E1067_context_OP.py','tools/qualify_E1067_context.py','tools/E1067_capture_return_OP.py']:
    put(source.replace('E1067','E1079'),(R/source).read_text().replace('E1067','E1079'))
for method,name in [('freeze','freeze'),('launch','launch'),('source','source'),('actual','final'),('prepare','prepare'),('record','record')]:
    put('tools/run_E1079_'+name+'_OP.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1079_lifecycle import '+method+'\n'+method+'()\n')
print('E1079 fresh manifest metadata/rootID+wholemarker/owned process/parameter proof/context lifecycle code created; no source request.')

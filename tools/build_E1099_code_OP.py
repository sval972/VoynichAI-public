"""Use qualified E1098 editions prospectively, leaving every old file unchanged."""
from pathlib import Path
import sys,json,ast,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
oldcall=read('data/metadata/E1098_input_spec.json')['call'];newcall=read('data/metadata/E1099_input_spec.json')['call'];sources=[r['new'] for r in read('data/metadata/E1098_code_lineage.json')['paths'] if r['new']!='tools/E1098_report_definition.py']+['tools/E1098_io.py','tools/prepare_E1098_owned_definition_OP.py'];rows=[]
for src in sources:
    dest=src.replace('E1098','E1099');t=(R/src).read_text().replace(json.dumps(oldcall,separators=(',',':')),json.dumps(newcall,separators=(',',':'))).replace('E1098','E1099')
    if src in ['tools/E1098_assessment.py','tools/E1098_assessment_qualification.py','tools/close_E1098_OP.py']:
        t=t.replace('hcii-lab.net','archive.org').replace('SCUT','Shelton').replace('COUCH','Tachygraphy');t=re.sub(r'\b(393|394)(?= closed scopes|closed)',lambda m:str(int(m[1])+1),t)
    if src=='tools/E1098_assessment.py':
        a="and u.path not in ['', '/']";assert a in t;t=t.replace(a,a+"\n        assert re.fullmatch(r'/details/[A-Za-z0-9][A-Za-z0-9_-]{0,79}/?',u.path,re.ASCII)")
    if src=='tools/E1098_assessment_qualification.py':
        t=t.replace('/owned/documentation.html','/details/OWNEDitem')
        at=t.index('    for primary,usable in ')
        extra="""    for path,want in [('/details/A',True),('/details/'+('A'*80),True),('/details/'+('A'*81),False),('/details/A/',True),('/details/A_B-1',True),('/details/',False),('/details/_A',False),('/details/-A',False),('/details/A.B',False),('/details/A%20B',False),('/download/A',False),('/metadata/A',False),('/details/A/B',False),('/search/A',False),('/details/AA//',False)]:
        p=dict(base,selected_URL='https://archive.org'+path);source=anchor+' '+p['selected_URL']
        try:check(p,source);accepted=True
        except Exception:accepted=False
        add(accepted is want)
"""
        t=t[:at]+extra+t[at:]
    if src=='tools/close_E1098_OP.py':t=t.replace('Shelton_Tachygraphy_DOCUMENT_LOCATOR_REPORT','SHELTON_TACHYGRAPHY_LOCATOR_REPORT').replace('Shelton-Tachygraphy documentation','Shelton/Tachygraphy item').replace('Shelton-Tachygraphy online documentation','Shelton/Tachygraphy primary item').replace('Shelton-Tachygraphy primary-document','Shelton/Tachygraphy primary-item')
    if src=='tools/prepare_E1098_owned_definition_OP.py':t=t.replace("data/metadata/E1097_stage_profile.json","data/metadata/E1098_stage_profile.json")
    assert 'E1087_runtime' not in t and 'E1087_code_freeze' not in t
    if dest.endswith('.py'):ast.parse(t)
    (R/dest).open('x',encoding='utf8',newline='\n').write(t);rows.append(dict(old=src,old_SHA256=sha(src),new=dest,new_SHA256=sha(dest)))
write('data/metadata/E1099_code_lineage.json',dict(utc=now(),prospective_editions_before_owned_tests=True,old_files_unchanged=True,rows=rows));print('E1099 relevant-stage prospective editions/itempath tests defined; no source or owned calls.')

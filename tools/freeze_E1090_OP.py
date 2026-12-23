from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1090_common as io
from tools.E1089_qualification_helpers import reject
assert io.prior.verify();assert io.prior.verify_map(io.read(io.REG)['bindings']);checks=0
# Hand full contracts; do not execute PDF or source APIs during predicate qualification.
def record(role,count,supported):
    rows=[dict(index=i+1,classification='STANDARD_FONT_SUBSTITUTE_DECLARED'if supported else'UNSUPPORTED_FONT_PROFILE')for i in range(count)]
    private=dict(engine='pypdf'if role=='A'else'MuPDF',embedding_is_metadata_declaration_only=True,document_text_API_calls=0,font_count=count,fonts=rows)
    for key in ['MediaBox_as_parsed','CropBox_as_parsed']if role=='A'else['MediaBox_as_returned','CropBox_as_returned','display_rect_as_returned']:private[key]=[0,0,100,100]
    return dict(common=dict(format='PDF',page_count=2,physical_PDF_page=2,all_page2_fonts_supported=supported,source_viewport_supported=True),private=private)
w={r:{n:record(r,1,True)for n in io.NAMES}for r in ['A','B']};w['A']['nested_unsupported']=record('A',0,True);w['B']['nested_unsupported']=record('B',1,False);assert io.assess(w)is True;checks+=1
z=copy.deepcopy(w);z['A']['nested_unsupported']=record('A',1,False);assert io.assess(z)is False;checks+=1
z=copy.deepcopy(w);z['A']['control']=record('A',0,True);assert io.assess(z)is None;checks+=1
for role in ['A','B']:
    for part,key,value in [('private','font_count',True),('private','font_count',129),('private','document_text_API_calls',True),('common','page_count',True),('common','physical_PDF_page',True),('common','all_page2_fonts_supported',1)]:
        z=copy.deepcopy(w);z[role]['control'][part][key]=value;assert reject(lambda:io.assess(z));checks+=1
    z=copy.deepcopy(w);z[role]['control']['private']['fonts'][0]['index']=2;assert reject(lambda:io.assess(z));checks+=1
paths=[io.REG,'experiments/E1090_NESTED_FONT_SCOPE_DIAGNOSTIC_PROTOCOL.md',io.prior.FREEZE,'tools/E1089_font_A.py','tools/E1089_font_B.py','tools/E1089_driver.py','tools/E1090_common.py','tools/E1090_actor.py','tools/freeze_E1090_OP.py','tools/run_E1090_OP.py','tools/close_E1090_OP.py']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in paths},predicate_hand_checks=checks,source_document_APIs=0));print('E1090 owned diagnostic/generator/literal checker frozen; typed hand predicates PASS; no PDF generation or source.')

"""New namespace only; unchanged old artifacts remain authoritative."""
from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(name,text):
    ast.parse(text)
    (R/name).open('x',encoding='utf8',newline='\n').write(text)
for suffix in ['io','driver','worker','reader_A','reader_B']:
    t=(R/f'tools/E1088_{suffix}.py').read_text().replace('E1088','E1092')
    t=t.replace('physical_PDF_page=2','physical_PDF_page=3').replace("value['physical_PDF_page']==2","value['physical_PDF_page']==3")
    t=t.replace('PHYSICAL PDF PAGE 2','PHYSICAL PDF PAGE 3').replace('SECOND_PAGE','THIRD_PAGE')
    t=t.replace('second-page','third-page').replace('secondpage','thirdpage').replace('wholepage2','wholepage3')
    t=t.replace('count>=2','count>=3').replace('doc.pages[1]','doc.pages[2]').replace('doc[1]','doc[2]').replace('page[1]','page[2]')
    t=t.replace('Navigation only;','Composition evidence only;')
    put(f'tools/E1092_{suffix}.py',t)
t=(R/'tools/E1088_lifecycle.py').read_text().split('\ndef semantic_check')[0].replace('E1088','E1092').replace('page2','page3').replace('secondpage','thirdpage').replace('navigation','composition')
t=t.replace("for scope in ['E1085','E1087']:","for scope in ['E1085','E1087','E1089']:")
put('tools/E1092_lifecycle.py',t)
t=(R/'tools/prepare_E1088_qualification_OP.py').read_text().replace('E1088','E1092')
put('tools/prepare_E1092_qualification_OP.py',t)
for phase in ['freeze','launch','final','prepare','record']:
    old=(R/f'tools/run_E1088_{phase}_OP.py').read_text()
    put(f'tools/run_E1092_{phase}_OP.py',old.replace('E1088','E1092'))
print('NEW E1092 fixed page3 reader/process/lifecycle methods prepared; old source files unchanged; no PDF or owned runs.')

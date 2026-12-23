from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
source=R/'tools/freeze_E938.py';text=source.read_text('utf8').replace('E938','E941').replace("tags=['OP_E941_paper_preparation_v1','OP_E941_registration_v1','OP_E941_qualification_v1','OP_E941_capture_qualification_v1']","tags=['OP_E941_search_preparation_v1','OP_E941_registration_v1','OP_E941_build_v1','OP_E941_qualification_v1','OP_E941_capture_qualification_v1']")
assert 'paper_preparation_v1'not in text;ast.parse(text);(R/'tools/freeze_E941.py').open('x',encoding='utf8',newline='\n').write(text)
print('E941 freezer prospectively derived; no source request.')

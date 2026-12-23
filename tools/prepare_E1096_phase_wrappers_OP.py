from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
for suffix,function in [('freeze','freeze'),('launch','launch'),('final','final'),('reading_prepare','prepare'),('reading_return','record')]:
    text="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1096_lifecycle import "+function+'\n'+function+'()\n'
    ast.parse(text);(R/('tools/run_E1096_'+suffix+'_OP.py')).open('x',encoding='utf8',newline='\n').write(text)
for p in (R/'tools').glob('*E1096*.py'):ast.parse(p.read_text(encoding='utf8'))
print('E1096 fixed phase wrappers defined and all current namespace Python ASTs valid; no trials.')

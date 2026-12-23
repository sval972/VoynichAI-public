from pathlib import Path
import ast
for name in ('run','verify','register'):
 p=next(Path('tools').glob(name+'_E169_*.py'));ast.parse(p.read_text(encoding='utf-8-sig'));print('Syntax checked',p)

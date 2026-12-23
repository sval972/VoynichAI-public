from pathlib import Path
import ast
p=Path('tools/E314_writing_bound_certificate_audit.py');tree=ast.parse(p.read_text(encoding='utf-8'));fun=next(f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=='audit_writing_search');lines=p.read_text(encoding='utf-8').splitlines();body='\n'.join(lines[fun.lineno-1:fun.end_lineno]).replace('def audit_writing_search(','def audit_template_search(');out=Path('tools/E317_template_certificate_audit.py');assert not out.exists();out.write_text('''"""Independent complete tree certificate for exact template-sum bounds."""
from fractions import Fraction as F
from itertools import product
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E295_forward_reference import matched_paths
from tools.E317_template_bound_reference import writing_bound

'''+body+'\n',encoding='utf-8');ast.parse(out.read_text(encoding='utf-8'));print('E317 independent template certificate prepared, no experiment run')

from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_E947.py').read_text().replace('E947','E950')
ast.parse(s);(R/'tools/freeze_E950.py').open('xb').write(s.encode())
print('E950 prospective freezer created from prior qualified release machinery; no query.')

from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
s=(R/'tools/note_scope_preserved_whitespace_OP.py').read_text()
s=s.replace("owned_pdf=path.startswith(root+'qualification/')and path.endswith('.pdf')","owned_pdf=path.startswith(root+'qualification/')and(path.endswith('.pdf')or bool(re.search(r'/source_[A-Za-z0-9_]+/entity[.]bin$',path)))")
s=s.replace('p[1-5]','p[1-6]').replace('note_scope_preserved_whitespace_OP.py','note_scope_preserved_whitespace_OP_v2.py')
s=s.replace('Only hash-bound ownedPDF xref format spaces','Only hash-bound ownedPDF (including mock-acquisition entity copies) xref format spaces')
ast.parse(s);(R/'tools/note_scope_preserved_whitespace_OP_v2.py').open('xb').write(s.encode())
print('New metadata-only format exception helper prepared; old helper and source bytes unchanged.')

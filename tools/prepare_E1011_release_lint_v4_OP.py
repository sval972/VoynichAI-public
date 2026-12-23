from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/check_E1011_release_lint_v3_OP.py').read_text().replace('qualification/v2/process/','qualification/operational_v3_v1/process/').replace('E1011_code_freeze.json','E1011_code_freeze_v3.json').replace('E1011_release_lint_capture_v3.json','E1011_release_lint_capture_v4.json').replace('E1011_release_preserved_fixture_lint_note.json','E1011_release_preserved_fixture_lint_note_v4.json')
(R/'tools/check_E1011_release_lint_v4_OP.py').open('x',encoding='utf8',newline='\n').write(s)
print('E1011 operational release3 exact frozen owned-fault lint wrapper prepared.')

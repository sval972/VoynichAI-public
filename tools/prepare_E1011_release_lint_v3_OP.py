from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/check_E1011_release_lint_v2_OP.py').read_text().replace('assert v.returncode==1 and','assert v.returncode in [1,2] and').replace('E1011_release_lint_capture_v2.json','E1011_release_lint_capture_v3.json')
(R/'tools/check_E1011_release_lint_v3_OP.py').open('x',encoding='utf8',newline='\n').write(s)
print('E1011 lint v3 preserves exact diagnostics and accepts Git whitespace-check status2; original wrappers retained.')

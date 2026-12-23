from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/check_E1044_completion_lint_OP.py').read_text(encoding='utf8').replace('E1044','E1051').replace('v0.19','__NEW__').replace('v0.18','v0.19').replace('__NEW__','v0.20')
(R/'tools/check_E1051_completion_lint_OP.py').open('x',encoding='utf8',newline='\n').write(s)

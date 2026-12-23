"""Only literal scope-name substitutions in versioned runtime wrappers."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for old,new in [('E816_io.py','E818_io.py'),('run_E816_pre_view.py','run_E818_pre_view.py'),('run_E816_final.py','run_E818_final.py')]:
    t=(R/'tools'/old).read_text(encoding='utf8').replace('E816','E818')
    with (R/'tools'/new).open('x',encoding='utf8') as f:f.write(t)
print('E818 wrappers created; no historical body opened.')

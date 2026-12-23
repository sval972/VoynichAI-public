"""Version new source-reading wrappers, preserving all earlier implementations."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for src,dst in [('E810_io.py','E816_io.py'),('run_E810_pre_view.py','run_E816_pre_view.py'),('run_E810_final.py','run_E816_final.py')]:
    text=(R/'tools'/src).read_text(encoding='utf8').replace('E810','E816').replace('E805','E814')
    if src=='E810_io.py':text=text.replace("read_text())","read_text(encoding='utf8'))")
    with (R/'tools'/dst).open('x',encoding='utf8') as f:f.write(text)
print('New E816 wrappers written; no source reads.')

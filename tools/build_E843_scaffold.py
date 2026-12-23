from pathlib import Path
R=Path(__file__).resolve().parents[1]
for a,b in [('E836_io.py','E843_io.py'),('E836_preflight.py','E843_preflight.py')]:
 text=(R/'tools'/a).read_text().replace('E836','E843');(R/'tools'/b).open('x',encoding='utf8').write(text)
print('E843 process/preflight scaffold created; actual14grid remains unrun.')

from pathlib import Path
R=Path(__file__).resolve().parents[1];t=(R/'tools/E818_io.py').read_text(encoding='utf8').replace('E818','E819')
with (R/'tools/E819_io.py').open('x',encoding='utf8') as f:f.write(t)
print('E819 owned-runtime wrapper created.')

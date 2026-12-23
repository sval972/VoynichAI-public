from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/E836_io.py').read_text().replace('E836','E840').replace('def verify():','def verify():\n    reg=read("data/metadata/E840_preregistration.json");assert sha(reg["source_path"])==reg["source_sha256"],"source changed"')
(R/'tools/E840_io.py').open('x',encoding='utf8').write(s)
s=(R/'tools/E836_preflight.py').read_text().replace('E836','E840');(R/'tools/E840_preflight.py').open('x',encoding='utf8').write(s)
print('E840 owned-process and prospective preflight scaffold created; no source outline access.')

from pathlib import Path
R=Path(__file__).resolve().parents[1]
t=(R/'tools/qualify_E1082_delivery_v2.py').read_text().replace("root=io.BASE+'/qualification/delivery/v2'","root=io.BASE+'/qualification/delivery/v3'").replace("'data/metadata/E1082_delivery_qualification.json'","'data/metadata/E1082_delivery_qualification_v3.json'")
with(R/'tools/qualify_E1082_delivery_v3.py').open('x',encoding='utf8',newline='\n')as f:f.write(t)
with(R/'experiments/E1082_DELIVERY_V2_BOOKKEEPING_FAILURE.md').open('x',encoding='utf8',newline='\n')as f:f.write('''# E1082 — Preserve delivery v2 exclusive-output collision

Owned v2 completed the two-target checks and reached the final metadata write,
which refused the existing v1 output with FileExistsError. Its guard is1, not
a completed qualification pass. Preserve all v1/v2 code, fixtures and logs; no
source capture/view or scientific outcome was involved. Fresh v3 uses its own
nested fixture root and distinct metadata output. No consumer/schema/rule/cap/
target changes. Freeze must require v3 metadata and terminal guard0.
''')
print('E1082 owned delivery v3 output isolated; original successful v1 and failed v2 preserved, zero source calls.')

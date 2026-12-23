from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_LR156.py').read_text(encoding='utf8').replace('LR156','LR159').replace('LR159_BOTANICAL_WEIGHT_REPOSITORY_METADATA_PROTOCOL','LR159_BOTANICAL_PLATE_CATALOGUE_SEED_PROTOCOL')
with (R/'tools/freeze_LR159.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/audit_LR156.py').read_text(encoding='utf8').replace('LR156','LR159')
with (R/'tools/audit_LR159.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

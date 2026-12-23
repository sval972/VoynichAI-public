from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_LR159.py').read_text(encoding='utf8').replace('LR159','LR160').replace('LR160_BOTANICAL_PLATE_CATALOGUE_SEED_PROTOCOL','LR160_SELECTED_BOTANICAL_ITEM_METADATA_PROTOCOL')
with (R/'tools/freeze_LR160.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/audit_LR159.py').read_text(encoding='utf8').replace('LR159','LR160')
with (R/'tools/audit_LR160.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

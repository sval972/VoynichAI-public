from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_E848.py').read_text(encoding='utf8').replace('E848','E849').replace('E849_OFFLINE_MODEL_METADATA_PREDICATE_AUDIT_PROTOCOL','E849_RETAINED_HERBAL_FIGURE_LINK_INVENTORY_PROTOCOL')
with (R/'tools/freeze_E849.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

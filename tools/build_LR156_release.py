from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_LR154.py').read_text(encoding='utf8').replace('LR154','LR156').replace('LR156_BOTANICAL_MODEL_REPOSITORY_IDENTITY_PROTOCOL','LR156_BOTANICAL_WEIGHT_REPOSITORY_METADATA_PROTOCOL').replace("len(q['actual_staged_driver_cases'])==10","len(q['actual_staged_driver_cases'])==7")
s=s.replace("'tools/E843_io.py',","'tools/E843_io.py','tools/LR154_reference.py',")
with (R/'tools/freeze_LR156.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/audit_LR154.py').read_text(encoding='utf8').replace('LR154','LR156')
with (R/'tools/audit_LR156.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

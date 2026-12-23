from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/freeze_LR154.py').read_text(encoding='utf8').replace('LR154','LR157').replace('LR157_BOTANICAL_MODEL_REPOSITORY_IDENTITY_PROTOCOL','LR157_PINNED_MODEL_CARD_AND_PREPROCESSING_PROTOCOL').replace("len(q['actual_staged_driver_cases'])==10","len(q['actual_staged_driver_cases'])==9")
s=s.replace("'tools/E843_io.py',","'tools/E843_io.py','tools/LR154_reference.py',")
with (R/'tools/freeze_LR157.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
s=(R/'tools/audit_LR154.py').read_text(encoding='utf8').replace('LR154','LR157').replace('no_model_code_weights_images_or_contact_authorized','no_sourcecommands_weights_images_install_model_or_contact_authorized')
with (R/'tools/audit_LR157.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['E848_worker','run_E848','E848_verify','E848_reader','record_E848_reading','run_E848_final','prepare_E848_reading']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('E848','E849')
 if name=='E848_verify':
  s=s.replace("'PREDICATE_DIAGNOSIS_ONLY' if complete","'RETAINED_LITERAL_LINKS_ONLY' if complete and value['ready']")
  s=s.replace("'EXPLORATORY_METADATA_UNDER_EXPLICIT_CHANGED_RULE' if value and value['projection']is not None else 'NOT_READY'","'CONTROL_IMAGE_NOT_ADMITTED'")
 if name=='E848_reader':s=s.replace('E849_OFFLINE_DIAGNOSIS_EXPLORATORY_CHANGED_RULE_LR156_UNCHANGED','E849_KNOWN_RETAINED_LINKS_UNVERIFIED_NO_REQUESTS_IMAGES_MODEL_NATIVE').replace('8192','16384')
 with (R/f'tools/{name.replace("E848","E849")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

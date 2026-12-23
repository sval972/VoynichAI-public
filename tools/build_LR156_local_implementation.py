from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['io','request','entity','entity_worker','preflight','reader']:
 s=(R/f'tools/LR154_{name}.py').read_text(encoding='utf8').replace('LR154','LR156').replace('bounded botanical model metadata research','bounded botanical weight repository metadata research')
 if name=='request':
  s=s.replace('index in [0,1]','index==0');s='\n'.join(l for l in s.split('\n') if not l.startswith(' if index==1:'))
 if name=='reader':s=s.replace('tree/README/weights','files/weights/preprocessing').replace('Two mutable observations, not atomic repository snapshot.','One source metadata observation, not verified file contents or model capability.')
 with (R/f'tools/LR156_{name}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
for name in ['run_LR154','LR154_verify','run_LR154_final','run_LR154_network_authorized','record_LR154_reading','prepare_LR154_reading']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('LR154','LR156')
 if name in ['run_LR154','LR154_verify']:
  s=s.replace('for i in [0,1]:','for i in [0]:').replace('max_GETs=2','max_GETs=1').replace('total_entity_cap=2*CAP','total_entity_cap=CAP').replace('total_entity_cap=1048576','total_entity_cap=524288').replace('second_request_requires_first_identity=True','single_metadata_request_only=True').replace('len(analysis)==2 or len(analysis)==1 and not analysis[0][\'ready\']','len(analysis)==1').replace('len(analyses)==2 or len(analyses)==1 and not analyses[0][\'ready\']','len(analyses)==1').replace('240','180').replace('<=1048576','<=524288').replace("end['max_GETs']==2","end['max_GETs']==1").replace("'REPOSITORY_IDENTITY_METADATA_ONLY'","'REPOSITORY_METADATA_ONLY'").replace("'DEFAULT_COMMIT_METADATA_ONLY' if len(analyses)==2 and analyses[1]['ready']","'REVISION_AND_FILE_LOCATORS_ONLY' if len(analyses)==1 and analyses[0]['ready']").replace("'NO_MODEL_CODE_WEIGHTS_NATIVE_OR_BOTANICAL_ADMISSION'","'NO_MODEL_WEIGHTS_OR_NATIVE_ADMISSION'").replace("'TWO_METADATA_STAGES_COMPLETED'","'ONE_METADATA_STAGE_COMPLETED'")
 if name=='run_LR154_network_authorized':s=s.replace('up to two exact public GitHub repository/commit metadata GETs only, second conditional on root identity','one exact public HuggingFace model metadata GET only')
 with (R/f'tools/{name.replace("LR154","LR156")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

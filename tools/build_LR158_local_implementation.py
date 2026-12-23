from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['LR156_io','LR156_request','LR156_entity','LR156_entity_worker','LR156_preflight','LR156_reader','run_LR156','LR156_verify','run_LR156_final','run_LR156_network_authorized','record_LR156_reading','prepare_LR156_reading']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('LR156','LR158').replace('bounded botanical weight repository metadata research','bounded pinned weight file metadata research')
 if name=='LR156_verify':s=s.replace("'REPOSITORY_METADATA_ONLY'","'PINNED_FILE_METADATA_ONLY'").replace("'REVISION_AND_FILE_LOCATORS_ONLY'","'CHECKSUM_LOCATOR_ONLY_WEIGHT_BYTES_UNVERIFIED'")
 if name=='run_LR156_network_authorized':s=s.replace('one exact public HuggingFace model metadata GET only','one exact public pinned HuggingFace file metadata GET only')
 with (R/f'tools/{name.replace("LR156","LR158")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

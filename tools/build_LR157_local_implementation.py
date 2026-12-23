from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['io','request','entity','entity_worker','preflight']:
 s=(R/f'tools/LR154_{name}.py').read_text(encoding='utf8').replace('LR154','LR157').replace('bounded botanical model metadata research','bounded pinned model card and configuration research')
 if name=='request':s=s.replace('URLS,CAP,HEADERS,plan','URLS,CAPS,HEADERS,plan').replace('byte_cap=CAP','byte_cap=CAPS[index]')
 if name=='entity':s=s.replace("'Accept':'application/json'","'Accept':'text/plain,application/json'").replace('len(b)==r[\'bytes\']<=524288','len(b)==r[\'bytes\']<=[65536,16384][index]')
 with (R/f'tools/LR157_{name}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)
for name in ['run_LR154_final','run_LR154_network_authorized']:
 s=(R/f'tools/{name}.py').read_text(encoding='utf8').replace('LR154','LR157').replace('repository/commit metadata GETs','pinned HuggingFace README/configuration GETs').replace('second conditional on root identity','second conditional on first verified document').replace('no_model_code_weights_images_or_contact_authorized','no_sourcecommands_weights_images_install_model_or_contact_authorized')
 with (R/f'tools/{name.replace("LR154","LR157")}.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

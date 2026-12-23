from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['driver','worker','io']:
    text=(R/('tools/E1067_'+name+'.py')).read_text().replace('E1067','E1068')
    if name=='io':text=text.replace('image_body_service_pointers_unselected=True','image_pixels_and_services_unopened=True')
    with(R/('tools/E1068_'+name+'.py')).open('x',encoding='utf8',newline='\n')as f:f.write(text)
print('E1068 complete process/ledger scaffold created; retained manifest not parsed.')

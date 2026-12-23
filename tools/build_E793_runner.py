from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E790.py').read_text()
s=s.replace('E790','E793').replace('source_token,request_url,analyze,stop_gate,CAP,TITLES','selection as choose,request_url,analyze,stop_gate,CAP')
a=s.index('def parent_source():');b=s.index('\ndef verify():',a)
s=s[:a]+"def parent_source():return (read('data/raw/external_methods/E789/00_entity.bin'),read('data/raw/external_methods/E790/00_entity.bin'),read('data/raw/external_methods/E792/00_entity.bin'))\n"+s[b:]
s=s.replace('source_token(parent_source())','choose(*parent_source())')
s=s.replace("selection['row_index']==9","selection['collection_row_index']==9 and selection['entry_index']==15 and selection['identifier']=='IT:FI0100_Plutei_30.29_0016'")
s=s.replace('i in (0,1,2)','i in (0,1)')
s=s.replace("request_url(i,selection['token'])","request_url(i,selection['token'],selection['identifier'] if i==0 else plan['pointer'])")
s=s.replace("    if i:assert read(OUT+'/00_analysis.json')['title_field_ready'] is True","    if i:assert read(OUT+'/00_analysis.json')['selected_pointer']==plan['pointer'] and read(OUT+'/metadata_gate.json')['pointer']==plan['pointer']")
s=s.replace('max_GETs=3,deadline_seconds=480','max_GETs=2,deadline_seconds=300')
s=s.replace("else:plans=[dict(index=0,kind='fields',url=request_url(0,selection['token']))]","else:plans=[dict(index=0,kind='query',identifier=selection['identifier'],url=request_url(0,selection['token'],selection['identifier']))]")
s=s.replace('remaining=480-','remaining=300-').replace('elapsed>480','elapsed>300')
s=s.replace("analyze(i,r,body,plan['url'])","analyze(i,r,body,plan['url'],selection['identifier'],selection['title'],plan.get('pointer'))")
a=s.index('        if i==0:\n');b=s.index('        i+=1\n',a)
s=s[:a]+'''        if i==0:
            if a.get('selected_record_index') is None:stop='NO_QUALIFIED_COMPONENT';break
            pointer=a['selected_pointer']
            write(OUT+'/metadata_gate.json',dict(utc=now(),source_record_index=a['selected_record_index'],pointer=pointer,identifier=selection['identifier'],source_analysis=OUT+'/00_analysis.json'))
            plans.append(dict(index=1,kind='descriptive_metadata',pointer=pointer,url=request_url(1,selection['token'],pointer)))
'''+s[b:]
s=s.replace('item_body_image_or_vocabulary_requests','manuscript_body_OCR_image_or_vocabulary_requests')
with (R/'tools/run_E793.py').open('x',encoding='utf8') as f:f.write(s)
with (R/'tools/run_E793_network_authorized.py').open('x',encoding='utf8') as f:f.write((R/'tools/run_E791_network_authorized.py').read_text().replace('E791','E793'))
print('E793 source-free runner construction complete')

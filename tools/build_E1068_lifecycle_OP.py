from pathlib import Path
R=Path(__file__).resolve().parents[1]
text=(R/'tools/E1066_lifecycle.py').read_text().replace('E1066','E1068').replace('OP_E1068_qualification_v2','OP_E1068_qualification_v1')
a=text.index('def parent():');b=text.index('def freeze():',a)
text=text[:a]+'''def parent():
 s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']<=s['body_cap']
 assert io.read('data/metadata/E1067_process_outcome.json')['primary']is True and io.read('results/E1067/v1/reading/return.json')['status']=='COMPLETE'
 a=io.read('results/E1065/v1/semantic_assessment.json');assert a['primary']is None and a['selected_URL']is None
'''+text[b:]
text=text.replace('whole-frame/URI/source-copy','whole-label/painting-profile/source').replace('actual_retained_field_parses','actual_retained_manifest_parses').replace('actual parse','actual retained manifest parse').replace('retained short-field parser','retained manifest mapping').replace('complete bounded parsed-URI','complete bounded selected-pointer')
text=text.replace('raw parsed-URI metadata','selected-pointer metadata').replace('len(raw)==i[\'bytes\']<=4096',"len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']")
with(R/'tools/E1068_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
for method,name in [('freeze','freeze'),('launch','launch'),('actual','final'),('prepare','prepare'),('record','record')]:
    code="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1068_lifecycle import "+method+'\n'+method+'()\n'
    with(R/('tools/run_E1068_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n')as f:f.write(code)
print('E1068 frozen-parent process lifecycle scaffold created; no actual source parse.')

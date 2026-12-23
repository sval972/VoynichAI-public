from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E793.py').read_text().replace('E793','E797')
s=s.replace('from tools.E797_contract import selection as choose,request_url,analyze,stop_gate,CAP','from tools.E797_contract import selection as choose,request_url,analyze,stop_gate,CAP\nfrom tools.E796_contract import tree\nfrom tools.E781_contract import strict_json')
a=s.index('def parent_source():');b=s.index('\ndef worker(i):',a)
s=s[:a]+'''def parent_source():
    parsed=dict(P1='RETAINED_COMPLETE_JSON_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**tree(strict_json((R/'data/raw/external_methods/E794/00_entity.bin').read_bytes())))
    assert parsed==read('results/E796/v1/run/00_analysis.json')
    return parsed,read('data/raw/external_methods/E789/00_entity.bin')

def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read(f'data/metadata/E797_{name}.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
    assert read('results/E796/v1/independent_audit.json')['status']=='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX'
    plan=read('results/E796/v1/index_reading/plan.json');assert plan['ready'] and len(plan['chunks'])==7
    for i,c in enumerate(plan['chunks']):assert read(f'results/E796/v1/index_reading/view_{i:03d}.json')['chunk']==c
    assert read('results/E796/v1/manual_index_observations.json')['metadata_index_read_once_after_terminal_audit']
'''+s[b:]
s=s.replace("selection['entry_index']==15 and selection['identifier']=='IT:FI0100_Plutei_30.29_0016'","selection['entry_index']==205 and selection['pointer']=='607272' and selection['filename']=='607273.url'")
s=s.replace("selection['identifier'] if i==0 else plan['pointer']","selection['pointer'] if i==0 else selection['filename']")
s=s.replace("    if i:assert read(OUT+'/00_analysis.json')['selected_pointer']==plan['pointer'] and read(OUT+'/metadata_gate.json')['pointer']==plan['pointer']","    if i:assert read(OUT+'/00_analysis.json')['url_request_ready'] and read(OUT+'/url_gate.json')['filename']==selection['filename']")
s=s.replace("kind='query',identifier=selection['identifier'],url=request_url(0,selection['token'],selection['identifier'])","kind='descriptive_metadata',pointer=selection['pointer'],url=request_url(0,selection['token'],selection['pointer'])")
s=s.replace("analyze(i,r,body,plan['url'],selection['identifier'],selection['title'],plan.get('pointer'))","analyze(i,r,body,plan['url'],selection)")
a=s.index('        if i==0:\n');b=s.index('        i+=1\n',a)
s=s[:a]+'''        if i==0:
            if not a.get('url_request_ready'):stop='METADATA_GATE_NOT_READY';break
            write(OUT+'/url_gate.json',dict(utc=now(),filename=selection['filename'],pointer=selection['pointer'],source_analysis=OUT+'/00_analysis.json'))
            plans.append(dict(index=1,kind='URL_item_metadata',filename=selection['filename'],url=request_url(1,selection['token'],selection['filename'])))
'''+s[b:]
s=s.replace('all_owned_children_ended=True,manuscript_body','all_owned_children_ended=True,URL_destinations_followed=0,manuscript_body')
with (R/'tools/run_E797.py').open('x',encoding='utf8') as f:f.write(s)
with (R/'tools/run_E797_network_authorized.py').open('x',encoding='utf8') as f:f.write((R/'tools/run_E791_network_authorized.py').read_text().replace('E791','E797'))
with (R/'tools/view_E797_next.py').open('x',encoding='utf8') as f:f.write((R/'tools/view_E796_next.py').read_text().replace('E796','E797').replace('index_reading','metadata_reading'))
print('E797 runner and metadata-only chunk viewer constructed without requests')

from pathlib import Path
R=Path(__file__).resolve().parents[1]
def put(p,s):
 with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(s)
s=(R/'tools/E1063_io.py').read_text().replace('E1063','E1066');at=s.index('def public(a):');end=s.index('\ndef exact_return',at);s=s[:at]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],projection=a['projection'],old_E1065_primary_and_pointer_still_None=True,new_source_requests=0)
def render(a):
 raw=('E1066 ALREADY-SEEN SHORT FIELD / RENDERING ADAPTER ONLY.\\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\\nDisplayed URI candidates, not accessed resources, authenticated hrefs or manuscript readings.\\n').encode('ascii');assert len(raw)<=4096;return raw
'''+s[end:];put('tools/E1066_io.py',s)
for stem in ['driver','worker']:
 s=(R/('tools/E1063_'+stem+'.py')).read_text().replace('E1063','E1066').replace('JSON_CONTRACT_REFUSAL','FIELD_CONTRACT_REFUSAL')
 if stem=='driver':s=s.replace("else:io.verify();io.guard('OP_E1066_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'","else:io.verify();io.guard('OP_E1066_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'and c=={k:s[k]for k in ['source','source_bytes','source_SHA256']}")
 else:s=s.replace("assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'","assert config==io.BASE+'/analysis_config.json'and dest==io.BASE+'/run/'+role+'.json'and c=={k:s[k]for k in ['source','source_bytes','source_SHA256']}")
 put('tools/E1066_'+stem+'.py',s)
for name,call in [('freeze_E1066','freeze'),('issue_E1066_launch','launch'),('run_E1066','actual'),('prepare_E1066_reading','prepare'),('record_E1066_reading','record'),('close_E1066','close')]:
 module='finish'if call=='close'else'lifecycle';put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1066_'+module+' import '+call+'\n'+call+'()\n')
print('E1066 retained-field process/IO scaffold prepared; no actual field parse/network.')

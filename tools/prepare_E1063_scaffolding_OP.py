from pathlib import Path
R=Path(__file__).resolve().parents[1]
def put(p,s):
 with(R/p).open('x',encoding='utf8',newline='\n')as f:f.write(s)
s=(R/'tools/E1057_io_v2.py').read_text().replace('E1057','E1063').replace("FREEZE='data/metadata/E1063_code_freeze_v2.json'","FREEZE='data/metadata/E1063_code_freeze.json'")
at=s.index(' from tools.E1053_partial_preservation');end=s.index('\ndef runtime():',at);s=s[:at]+" from tools.OP012_io import no_partial_backfill\n assert no_partial_backfill()\n"+s[end:]
at=s.index('def public(a):');end=s.index('\ndef exact_return(',at);s=s[:at]+'''def public(a):
 return dict(P0=a['P0'],status=a['status'],primary=a['primary'],complete_ledgers_identical=a['complete_ledgers_identical'],projection=a['projection'],article_content_unread=True)
def render(a):
 raw=('E1063 BOUNDED CATALOGUE METADATA ONLY.\\n'+json.dumps(public(a),ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\\nNo article identity/method/physical truth/decipherment or automatic source opening.\\n').encode('ascii');assert len(raw)<=32768;return raw
'''+s[end:];put('tools/E1063_io.py',s)
s=(R/'tools/E1057_driver_v2.py').read_text().replace('E1057','E1063').replace('E1063_io_v2','E1063_io').replace('E1063_worker_v2','E1063_worker').replace('65536','262144').replace('XML_CONTRACT_REFUSAL','JSON_CONTRACT_REFUSAL');put('tools/E1063_driver.py',s)
s=(R/'tools/E1057_worker_v2.py').read_text().replace('E1057','E1063').replace('E1063_io_v2','E1063_io');put('tools/E1063_worker.py',s)
for name,call in [('freeze_E1063','freeze'),('issue_E1063_launch','launch'),('run_E1063','actual'),('prepare_E1063_reading','prepare'),('record_E1063_reading','record'),('close_E1063','close')]:
 module='E1063_finish'if call=='close'else'E1063_lifecycle';put('tools/'+name+'.py','from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.'+module+' import '+call+'\n'+call+'()\n')
print('E1063 bounded metadata process/IO entrypoints prepared; no request.')

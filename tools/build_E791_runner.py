"""One-time source-free construction preserving old frozen files byte for byte."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'tools/run_E790.py').read_text()
s=s.replace('from tools.E790_contract import source_token,request_url,analyze,stop_gate,CAP,TITLES','from tools.E791_contract import selection,request_url,analyze,stop_gate,CAP,TERMS')
s=s.replace('E790','E791')
s=s.replace("def parent_source():return json.loads((R/'data/raw/external_methods/E789/00_entity.bin').read_bytes())","def parent_source():return (json.loads((R/'data/raw/external_methods/E789/00_entity.bin').read_bytes()),json.loads((R/'data/raw/external_methods/E790/00_entity.bin').read_bytes()))")
s=s.replace('source_token(parent_source())','selection(*parent_source())')
# Avoid shadowing function name in worker/parent locals.
s=s.replace('from tools.E791_contract import selection,','from tools.E791_contract import selection as choose,').replace('selection(*parent_source())','choose(*parent_source())')
s=s.replace("selection['row_index']==9","selection['collection_row_index']==9 and selection['field_row_index']==12")
s=s.replace("i in (0,1,2)","i in (0,1)")
s=s.replace("    if i:assert read(OUT+'/00_analysis.json')['title_field_ready'] is True\n",'')
s=s.replace('max_GETs=3,deadline_seconds=480','max_GETs=2,deadline_seconds=300')
s=s.replace("else:plans=[dict(index=0,kind='fields',url=request_url(0,selection['token']))]","else:plans=[dict(index=j,kind='query',logical_term=t,url=request_url(j,selection['token'])) for j,t in enumerate(TERMS)]")
s=s.replace('remaining=480-','remaining=300-').replace('elapsed>480','elapsed>300')
s=s.replace("a=analyze(i,r,body,plan['url'])","a=analyze(r,body,plan['url'])")
start=s.index('        if i==0:\n');end=s.index('        i+=1\n',start);s=s[:start]+s[end:]
with (R/'tools/run_E791.py').open('x',encoding='utf8') as f:f.write(s)
wrapper="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.run_E789 import write,now\nfrom tools.run_E791 import main\nwrite('data/metadata/E791_network_permission.json',dict(utc=now(),sandbox_permissions='require_escalated',trusted_tool_call_not_independent_cryptographic_or_human_proof=True))\nmain()\n"
with (R/'tools/run_E791_network_authorized.py').open('x',encoding='utf8') as f:f.write(wrapper)
print('Constructed E791 runner and authorization wrapper; no source requests')

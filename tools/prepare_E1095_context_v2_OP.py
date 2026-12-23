from pathlib import Path
import sys,copy,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not (R/'results/E1095/v1/owned_context/network_result.json').exists()
archive=R/'results/E1095/v1/owned_context/definition_v1';archive.mkdir(exist_ok=False)
for name in ['E1095_io.py','E1095_preflight.py','prepare_E1095_context_OP.py','owned_E1095_network_preflight.py']:
    (archive/name).open('xb').write((R/'tools'/name).read_bytes())
p=R/'tools/E1095_io.py';t=p.read_text();old="NETWORK='data/metadata/E1095_owned_network_preflight_manifest.json'";assert t.count(old)==1;t=t.replace(old,"NETWORK='data/metadata/E1095_owned_network_preflight_manifest_v2.json'");ast.parse(t);p.write_text(t,encoding='utf8',newline='\n')
t=(R/'tools/E1095_preflight.py').read_text().replace('E1095_owned_network_preflight_manifest.json','E1095_owned_network_preflight_manifest_v2.json').replace('E1095_network_preflight_tool_arguments.json','E1095_network_preflight_tool_arguments_v2.json').replace('OP_E1095_network_preflight_v1','OP_E1095_network_preflight_v2').replace('network_result.json','network_result_v2.json').replace('network_original_tool_chain.json','network_original_tool_chain_v2.json')
ast.parse(t);(R/'tools/E1095_preflight_v2.py').open('x',encoding='utf8').write(t)
text="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1095_preflight_v2 import run\nrun()\n";ast.parse(text);(R/'tools/owned_E1095_network_preflight_v2.py').open('x',encoding='utf8').write(text)
from tools import E1095_io as io
m=copy.deepcopy(read('data/metadata/E1095_owned_network_preflight_manifest.json'));m['utc']=now();m['runtime_files']=io.runtime()
paths=set(m['bindings'])|{'tools/E1095_preflight_v2.py','tools/owned_E1095_network_preflight_v2.py','tools/prepare_E1095_context_v2_OP.py','data/metadata/E1095_owned_network_preflight_manifest.json'}
paths.update(p.relative_to(R).as_posix() for p in archive.iterdir() if p.is_file())
m['bindings']={p:sha(p) for p in sorted(paths)};m['thin_launcher_pinned_before_any_execution']=True
write('data/metadata/E1095_owned_network_preflight_manifest_v2.json',m)
a=read('data/metadata/E1095_network_preflight_tool_arguments.json');a['cmd']=a['cmd'].replace('owned_E1095_network_preflight.py','owned_E1095_network_preflight_v2.py').replace('OP_E1095_network_preflight_v1','OP_E1095_network_preflight_v2');a['justification']='Verify the E1095 owned marker, full runtime and all used code including its launcher in the prospective reviewed context; zero network requests.'
write('data/metadata/E1095_network_preflight_tool_arguments_v2.json',a)
write('data/metadata/E1095_preflight_definition_hardening_v2.json',dict(utc=now(),unexecuted_v1_preserved=True,v1_result_and_chain_absent=True,old_code_snapshot_root=archive.relative_to(R).as_posix(),correction='Bind the actual thin launcher and all helper code before the first context trial.',new_manifest='data/metadata/E1095_owned_network_preflight_manifest_v2.json',new_plan='data/metadata/E1095_network_preflight_tool_arguments_v2.json',actual_network_requests=0,actual_context_trials_before_hardening=0))
print('E1095 unexecuted v1 definition archived; prospective v2 pins actual launcher/full used code; zero source/context trials.')

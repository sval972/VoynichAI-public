from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
def put(p,t):ast.parse(t);(R/p).open('x',encoding='utf8',newline='\n').write(t)
t=(R/'tools/E1084_driver.py').read_text().replace('E1084','E1095')
t=t.replace(" c=io.read(config);s=io.read(io.SPEC);source=c['source'];assert", " c=io.read(config);s=io.read(io.SPEC);source=c['source']\n if owned:assert io.local(source).is_relative_to(io.local(io.BASE+'/qualification'))\n assert")
a="if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))";assert a in t;t=t.replace(a,a+';io.verify(io.OWNED)')
a="assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)";assert a in t;t=t.replace(a,"assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid() and type(v['runtime_gate_pass']) is bool and type(v['reader_callback_entries']) is int and v['reader_callback_entries']==(1 if v['runtime_gate_pass'] else 0);values.append(v)")
a="v['status']in ['COMPLETE','CONTRACT_REFUSAL']and(v['projection']is None)==(v['status']=='CONTRACT_REFUSAL')";assert a in t;t=t.replace(a,"v['status'] in ['COMPLETE','CONTRACT_REFUSAL','PRE_READ_GATE_REFUSAL'] and (v['projection'] is None)==(v['status']!='COMPLETE')")
t=t.replace('STATIC_INDEX_CONTRACT_REFUSAL','STATIC_BYTE_LINK_CONTRACT_REFUSAL');put('tools/E1095_driver.py',t)
t=(R/'tools/prepare_E1084_context_OP.py').read_text().replace('E1084','E1095')
t=t.replace("'tools/E1074_partial_preservation.py']","'tools/E1074_partial_preservation.py','tools/E1092_partial_preservation.py','data/metadata/E1092_process_partial.json','tools/E1084_io.py','tools/E1087_runtime.py','tools/E1087_io.py','data/metadata/E1087_code_freeze.json']")
t=t.replace('provider-index HTML GET','candidate-introduction HTML GET').replace('index HTML GET','candidate HTML GET')
put('tools/prepare_E1095_context_OP.py',t)
t=(R/'tools/qualify_E1084_context.py').read_text().replace('E1084','E1095');put('tools/qualify_E1095_context.py',t)
t=(R/'tools/qualify_E1084_response_cleanup.py').read_text().replace('E1084','E1095');put('tools/qualify_E1095_response_cleanup.py',t)
print('E1095 new gated driver/context/cleanup methods prepared; no source or owned executions.')

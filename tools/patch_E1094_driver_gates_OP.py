from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];p=R/'tools/E1094_driver.py';t=p.read_text()
a="if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))"
b=a+';io.verify(io.OWNED)';assert t.count(a)==1;t=t.replace(a,b)
a="v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)"
b="v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid() and type(v['runtime_gate_pass']) is bool and type(v['reader_callback_entries']) is int and v['reader_callback_entries']==(1 if v['runtime_gate_pass'] else 0);values.append(v)"
assert t.count(a)==1;t=t.replace(a,b);ast.parse(t);p.write_text(t,encoding='utf8',newline='\n')
print('E1094 fresh driver production gates/callback types added before qualifications/source; no old code modified.')

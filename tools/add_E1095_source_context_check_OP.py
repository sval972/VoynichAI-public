from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];p=R/'tools/E1095_acquisition_check.py';t=p.read_text()
a="io.guard('OP_E1095_source_v1')";assert t.count(a)==1
t=t.replace(a,"g=io.guard('OP_E1095_source_v1')\n    from tools.E1095_source_context_contract import check as source_context_check\n    assert source_context_check(g,io.read(root+'/request_intent.json'),meta,s['url'],io.sha('data/metadata/E1095_source_tool_arguments.json'),io.sha(root+'/launch_permit.json'))")
ast.parse(t);p.write_text(t,encoding='utf8',newline='\n')
print('E1095 new independent source guard/PID/UTC/argument/permit linkage added before qualifications or request.')

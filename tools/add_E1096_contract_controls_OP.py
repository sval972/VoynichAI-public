from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1];p=R/'tools/qualify_E1096_owned_OP.py';t=p.read_text()
a='for role in ROLES:\n    callback_result=callback(role,root+';assert a in t
t=t.replace(a,'callback_values={}\nfor role in ROLES:\n    callback_result=callback(role,root+',1)
a="callback_result['controlled_open_calls']==(1 if role=='REVIEWED_NETWORK_HTML' else 0))";assert a in t;t=t.replace(a,a+";callback_values[role]=callback_result",1)
a='paths=[p.relative_to(R).as_posix()';at=t.index(a)
t=t[:at]+"from tools.E1096_contract_qualification import run as contract_controls\ncontract_controls(check,master,reader,f,callback_values)\n"+t[at:]
ast.parse(t);p.write_text(t,encoding='utf8',newline='\n');print('E1096 independent full context-contract mutation controls added before definition/qualification/actual trials.')

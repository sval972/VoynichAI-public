from pathlib import Path
import ast
R=Path(__file__).resolve().parents[1]
t=(R/'tools/record_E1095_pre_source_stop_OP.py').read_text()
a='log=R/gp.replace(\'_guard.json\',\'.log\');text=log.read_text();assert \'PermissionError: [Errno 13]\' in text and "envs\\\\E1056_pdf2\\\\bin\\\\pymupdf.exe" in text and \'E1087_runtime.py\' in text'
assert t.count(a)==1
b="""log=R/gp.replace('_guard.json','.log');text=log.read_text();assert 'PermissionError: [Errno 13]' in text and 'E1087_runtime.py' in text
import ast as diagnostic_ast
line=next(v for v in text.splitlines() if v.startswith('PermissionError: [Errno 13]'))
reported=diagnostic_ast.literal_eval(line.split('Permission denied: ',1)[1]);assert type(reported) is str and reported.replace(chr(92),'/').endswith('/envs/E1056_pdf2/bin/pymupdf.exe')
"""
t=t.replace(a,b)
t=t.replace("paths={'tools/E1095_technical_preservation.py'", "paths={'logs/storage_resume_2026_10_03/OP_E1095_stop_record_v1_guard.json','logs/storage_resume_2026_10_03/OP_E1095_stop_record_v1.log','tools/record_E1095_pre_source_stop_v2_OP.py','tools/E1095_technical_preservation.py'")
ast.parse(t);(R/'tools/record_E1095_pre_source_stop_v2_OP.py').open('x',encoding='utf8').write(t)
print('E1095 bookkeeping v1 failed on escaped traceback spelling before metadata write; v2 parses only the owned diagnostic filename repr, never opens that path.')

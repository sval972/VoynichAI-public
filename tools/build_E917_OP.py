from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,local
assert read('data/metadata/E917_preregistration.json')['before_implementation_or_access']
def put(name,text):
 if name.endswith('.py'):ast.parse(text)
 with local(name).open('xb')as f:f.write(text.encode('utf8'))
def clone(name):return local('tools/'+name.replace('E917','E914')).read_text(encoding='utf8').replace('E914','E917')
for name in ['E917_io.py','E917_worker.py','E917_clock.py','issue_E917_launch_permit.py','authorize_E917_call.py','record_E917_reading.py']:
 put('tools/'+name,clone(name))
a=clone('E917_contract.py');a=a[:a.index('    occurrences = []')]+'''    return dict(representation=mode, full_representation_scalars=len(full),
        serialized_return_bytes=len(serialized), window_scalars=len(window), unread_remainder_scalars=remainder,
        window=window,full_representation_UTF8_SHA256=hashlib.sha256(full.encode('utf8')).hexdigest(),
        unread_remainder_UTF8_SHA256=hashlib.sha256(full[8000:].encode('utf8')).hexdigest(),
        window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),tool_raised=envelope['tool_raised'])
'''
put('tools/E917_contract.py',a)
b=clone('E917_reference.py');b=b[:b.index(' window=text[:8000]')]+''' window=text[:8000];tail=len(text)-len(window)
 return dict(representation=kind,full_representation_scalars=len(text),serialized_return_bytes=size,
  window_scalars=len(window),unread_remainder_scalars=tail,window=window,
  full_representation_UTF8_SHA256=hashlib.sha256(text.encode('utf8')).hexdigest(),
  unread_remainder_UTF8_SHA256=hashlib.sha256(text[8000:].encode('utf8')).hexdigest(),
  window_UTF8_SHA256=hashlib.sha256(window.encode('utf8')).hexdigest(),tool_raised=raw['tool_raised'])
'''
put('tools/E917_reference.py',b)
f=clone('final_E917.py');f=f.replace("stage='NOT_READY_CONTRACT'if proj is None else'SOURCE_TOOL_EXCEPTION'if proj['tool_raised']else'CANDIDATE_LITERAL_URL_ONLY'if proj['selected_URL']else'NO_NEW_CANDIDATE_IN_REGISTERED_WINDOW'", "stage='NOT_READY_CONTRACT'if proj is None else'SOURCE_TOOL_EXCEPTION'if proj['tool_raised']else'WINDOW_RETAINED_PENDING_READING'")
f=f.replace("prediction_pass=proj['prediction_pass']if proj is not None else None",'prediction_pass=None').replace("'/independent_audit.json'","'/window_audit.json'")
put('tools/window_E917.py',f)
p=clone('prepare_E917_reading.py').replace("'/independent_audit.json'","'/window_audit.json'").replace("OP_E917_final_v1","OP_E917_window_v1")
put('tools/prepare_E917_reading.py',p)
print('E917 frozen-window scaffolding created; no source access.')

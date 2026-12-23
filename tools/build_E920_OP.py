from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read
assert read('data/metadata/E920_preregistration.json')['before_implementation_or_search']
def put(path,text):
 if path.endswith('.py'):ast.parse(text)
 with local(path).open('xb')as out:out.write(text.encode('utf8'))
for name in ['E920_clock.py','authorize_E920_call.py','issue_E920_launch_permit.py','prepare_E920_reading.py','record_E920_reading.py','E920_worker.py']:
 s=local('tools/'+name.replace('E920','E914')).read_text(encoding='utf8').replace('E914','E920')
 if name=='E920_worker.py':s=s.replace('from tools.E896_common import read, write, sha, local','from tools.E920_io import read, write, sha, local')
 put('tools/'+name,s)
put('tools/E920_io.py',local('tools/E918_io.py').read_text(encoding='utf8').replace('E918','E920'))
s=local('tools/E914_contract.py').read_text(encoding='utf8')
first=s.index('CLOSED=');last=s.index('\ndef project',first)
s=s[:first]+'''PATTERN=re.compile(r'(?<![A-Za-z0-9_:/@?&#=.-])https?://vc\\.ee\\.duth\\.gr/[A-Za-z0-9][A-Za-z0-9._~/-]{0,239}(?=$|[\\s"\\x27()\\[\\]{}<>`,])')
'''+s[last:]
s=s.replace("'hisdb'not in", "'dibco'not in").replace("eligible=url.rstrip('/')!=CLOSED",'eligible=True')
s=s.replace("reason='NEW_LITERAL_LEAD_ONLY'if eligible else'CLOSED_ROUTE_INELIGIBLE'", "reason='LITERAL_LEAD_ONLY'")
put('tools/E920_contract.py',s)
print('E920 scoped wrapper/regex/worker adapters created; new manual reference required.')

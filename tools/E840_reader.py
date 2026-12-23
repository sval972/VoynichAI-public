from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E840_io as io
B=io.BASE+'/reading'
def projection(a):
 c=a.get('comparison')
 if a['P0']!='PASS_SCOPED_PROVENANCE' or not c or c['P1'] not in ['OUTLINE_MAP_METADATA_ONLY','EMPTY_OUTLINE_METADATA']:return ''
 text=json.dumps(c['common_map'],ensure_ascii=True,separators=(',',':'))
 if len(text)>40000:raise ValueError('ASCII projection cap')
 return text
def prepare():
 io.verify();a=io.read(io.BASE+'/independent_audit.json')
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 text=projection(a);io.local(B).mkdir(exist_ok=False)
 with io.local(B+'/ledger.txt').open('x',encoding='ascii',newline='') as f:f.write(text)
 io.write(B+'/plan.json',dict(utc=io.now(),audit_sha256=io.sha(io.BASE+'/independent_audit.json'),ledger_sha256=io.sha(B+'/ledger.txt'),characters=len(text),chunk_characters=8000,chunks=(len(text)+7999)//8000,outline_metadata_only=True))
 print(json.dumps(dict(characters=len(text),chunks=(len(text)+7999)//8000)))
def view(n):
 io.verify();p=io.read(B+'/plan.json');assert type(n) is int and 0<=n<p['chunks'] and io.sha(B+'/ledger.txt')==p['ledger_sha256'] and io.sha(io.BASE+'/independent_audit.json')==p['audit_sha256']
 for j in range(n):assert io.read(B+f'/return_{j:02}.json')['status']=='COMPLETE'
 text=io.local(B+'/ledger.txt').read_text(encoding='ascii')[n*8000:(n+1)*8000]
 io.write(B+f'/intent_{n:02}.json',dict(utc=io.now(),index=n,characters=len(text),offset=n*8000,sha256=hashlib.sha256(text.encode('ascii')).hexdigest(),ledger_sha256=p['ledger_sha256']));print(text)
def record(n,status):
 assert status in ['COMPLETE','PARTIAL','TRUNCATED'];v=io.read(B+f'/intent_{n:02}.json');io.write(B+f'/return_{n:02}.json',dict(utc=io.now(),index=n,characters=v['characters'],status=status,intent_sha256=io.sha(B+f'/intent_{n:02}.json')))
if __name__=='__main__':
 if sys.argv[1:]==['prepare']:prepare()
 elif len(sys.argv)==3 and sys.argv[1]=='view':view(int(sys.argv[2]))
 elif len(sys.argv)==4 and sys.argv[1]=='record':record(int(sys.argv[2]),sys.argv[3])
 else:raise ValueError('prepare | view INDEX | record INDEX STATUS')

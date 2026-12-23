"""Whitelisted metadata only; exclusive chunks with explicit return receipts."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E836_io as io
B=io.BASE+'/reading'
def projection(a):
 if a['P0']!='PASS_SCOPED_PROVENANCE' or not a.get('gates') or a['gates']['P3']!='FILE_INVENTORY_METADATA_ONLY':return ''
 v=a['gates'];out={k:v[k] for k in ['raw_record_id','raw_record_id_type','metadata_fields','file_schema','file_records','file_count','expected_name_presence']}
 text=json.dumps(out,ensure_ascii=True,separators=(',',':'))
 if len(text)>100000:raise ValueError('projection cap; no partial selection')
 return text
def prepare():
 io.verify();a=io.read(io.BASE+'/independent_audit.json')
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 text=projection(a);io.local(B).mkdir(exist_ok=False)
 with io.local(B+'/ledger.txt').open('x',encoding='ascii',newline='') as f:f.write(text)
 io.write(B+'/plan.json',dict(utc=io.now(),audit_sha256=io.sha(io.BASE+'/independent_audit.json'),ledger_sha256=io.sha(B+'/ledger.txt'),characters=len(text),chunk_size=8000,chunks=(len(text)+7999)//8000,description_or_abstract_projected=False))
 print(json.dumps(dict(characters=len(text),chunks=(len(text)+7999)//8000)))
def view(n):
 io.verify();p=io.read(B+'/plan.json');assert type(n) is int and 0<=n<p['chunks'] and io.sha(B+'/ledger.txt')==p['ledger_sha256']
 if n:
  for i in range(n):assert io.read(B+f'/return_{i:02}.json')['status']=='COMPLETE'
 text=io.local(B+'/ledger.txt').read_text(encoding='ascii');part=text[n*8000:(n+1)*8000]
 io.write(B+f'/intent_{n:02}.json',dict(utc=io.now(),index=n,offset=n*8000,characters=len(part),sha256=hashlib.sha256(part.encode('ascii')).hexdigest(),ledger_sha256=p['ledger_sha256']))
 print(part)
def record(n,status):
 assert status in ['COMPLETE','TRUNCATED','PARTIAL'];v=io.read(B+f'/intent_{n:02}.json')
 io.write(B+f'/return_{n:02}.json',dict(utc=io.now(),index=n,status=status,intent_sha256=io.sha(B+f'/intent_{n:02}.json'),characters=v['characters']))
if __name__=='__main__':
 if sys.argv[1:]==['prepare']:prepare()
 elif len(sys.argv)==3 and sys.argv[1]=='view':view(int(sys.argv[2]))
 elif len(sys.argv)==4 and sys.argv[1]=='record':record(int(sys.argv[2]),sys.argv[3])
 else:raise ValueError('prepare | view INDEX | record INDEX STATUS')

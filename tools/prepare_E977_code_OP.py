from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E977_preregistration.json')['bindings'].items():assert sha(p)==h,p
url=read('data/metadata/E977_source_spec.json')['url'];oldurl="https://api.crossref.org/works?query.title=Cipher+Key+Instructions+in+Early+Modern+Europe%3A+Analysis+and+Text+Edition&rows=3&select=DOI%2Ctitle%2CURL%2Clink%2Ctype%2Cissued"
names=['E973_request.py','E973_packet.py','E973_headers_A.py','E973_headers_B.py','E973_io.py','E973_driver.py','E973_worker.py','E973_actual_driver_entry.py','E973_fixture_source_worker.py','E973_qualification_helpers.py','authorize_E973_call.py','build_E973_OP.py','final_E973.py','freeze_E973.py','issue_E973_launch_permit.py','prepare_E973_reading.py','record_E973_reading.py','qualify_E973.py','qualify_E973_outer.py','prepare_E973_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E973','E977').replace(oldurl,url)
 if name=='E973_worker.py':s=s.replace('E977_catalogue_A','E977_tree_A').replace('E977_catalogue_B','E977_tree_B')
 if name=='E973_io.py':
  at=s.index(' for p in [REG,FREEZE]:');s=s[:at]+''' a=read('data/metadata/E976_process_partial.json');assert a['actual_claim_actors_started']==0 and all(not local(p).exists()for p in a['original_missing_paths'])
'''+s[at:]
 if name=='E973_qualification_helpers.py':
  a=s.index('Q=');b=s.index('\ndef body(c):',a)
  s=s[:a]+'''Q=io.BASE+'/qualification'
def catalogue(negative=False):
 h='1'*40;url='https://api.github.com/repos/danielgaskell/voynich/git/'
 return dict(sha=h,url=url+'trees/'+h,truncated=negative,tree=[dict(path='owned.txt',mode='100644',type='blob',sha='2'*40,size=13,url=url+'blobs/'+'2'*40)])
'''+s[b:]
 if name=='qualify_E973.py':
  s=s.replace('E977_catalogue_A','E977_tree_A').replace('E977_catalogue_B','E977_tree_B')
  a=s.index("metadata('positive'");b=s.index('sources={}',a);s=s[:a]+(R/'tools/E977_tree_cases.txt').read_text('utf8')+'\n'+s[b:]
 if name=='record_E973_reading.py':s=s.replace('catalogue metadata only; no article or raw header read','repository tree metadata only; no file contents or raw header read')
 ast.parse(s);(R/'tools'/name.replace('E973','E977')).open('xb').write(s.encode())
for name in ['tools/E977_tree_A.py','tools/E977_tree_B.py','tools/close_E977.py']:ast.parse((R/name).read_text('utf8'))
write('data/metadata/E977_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},new_independent_tree_interpreters=True,E976_original_absences_checked=True,no_source_request=True))
print('E977 oneGET/packet/header/outers adapted with separate tree validators; no source access.')

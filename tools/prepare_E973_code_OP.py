from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E973_preregistration.json')['bindings'].items():assert sha(p)==h,p
url=read('data/metadata/E973_query_seed.json')['URL'];names=['E962_request.py','E962_packet.py','E962_headers_A.py','E962_headers_B.py','E969_io.py','E969_driver.py','E969_worker.py','E969_actual_driver_entry.py','authorize_E969_call.py','build_E969_OP.py','final_E969.py','freeze_E969.py','issue_E969_launch_permit.py','prepare_E969_reading.py','record_E969_reading.py','qualify_E969_outer.py','prepare_E969_stage_manifest_OP.py']
for name in names:
 s=(R/'tools'/name).read_bytes().decode().replace('\r\n','\n').replace('E962','E973').replace('E969','E973')
 if name.startswith('E962'):
  s=s.replace('https://cl.lingfil.uu.se/~bea/borg/',url).replace('text/html, application/xhtml+xml','application/json').replace("['text/html','application/xhtml+xml']","['application/json']").replace("{'utf-8':'utf-8','iso-8859-1':'iso8859-1','windows-1252':'cp1252'}","{'utf-8':'utf-8'}")
 if name=='E969_worker.py':s=s.replace('E973_location_A','E973_catalogue_A').replace('E973_location_B','E973_catalogue_B').replace('import project','import inspect_packet as project').replace('OverflowError):','OverflowError,RecursionError):').replace('UNSUPPORTED_HEAD_PACKET','UNSUPPORTED_CATALOGUE_PACKET')
 if name=='authorize_E969_call.py':s=s.replace("method='HEAD'","method='GET'").replace('no_redirect_no_body_no_retry','no_redirect_no_article_no_retry')
 if name=='prepare_E969_reading.py':s=s.replace('len(text)<=12000',"len(text)<=io.read(io.REG)['projection_scalar_cap']")
 if name=='record_E969_reading.py':s=s.replace('raw_headers_or_body_not_read=True','raw_headers_private_errors_unadmitted_fields_not_human_read=True').replace('no body or raw header read','catalogue metadata only; no article or raw header read')
 if name=='qualify_E969_outer.py':
  needle="('negative',dict(status=200,headers=[]),False)";assert needle in s;s=s.replace(needle,"('negative',dict(negative=True),False)")
 if name=='freeze_E969.py':s=s.replace('owned_HEAD_body_tripwire_never_called','owned_GET_source_contract_qualified').replace('before_actual_HEAD=True','before_actual_catalogue_GET=True')
 ast.parse(s);(R/'tools'/name.replace('E962','E973').replace('E969','E973')).open('xb').write(s.encode())
for p in(R/'tools').glob('*E973*.py'):ast.parse(p.read_bytes().decode())
write('data/metadata/E973_code_preparation.json',dict(utc=now(),templates={p:sha(p)for p in ['tools/'+n for n in names]},GET_source_contract_from_E962_and_immutable_outers_from_E969=True,only_application_JSON_UTF8_admitted=True,new_independent_JSON_title_DOI_interpreters=True,old_local_parent_and_closed_tails_not_read=True,no_request_or_actual_evaluation=True));print('E973 GET/packet/header and catalogue framework prepared, no request.')

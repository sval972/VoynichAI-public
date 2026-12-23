from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
f=read('data/metadata/E1006_code_freeze.json');bindings={}
def emit(old,new,t):
 ast.parse(t);(R/new).open('x',encoding='utf8',newline='\n').write(t);bindings[old]=sha(old)
def get(p):
 assert sha(p)==f['bindings'][p];return (R/p).read_text()
for role in ['A','B']:
 old='tools/E977_headers_'+role+'.py';t=get(old).replace("['application/json']","['application/octet-stream','application/zip','application/x-zip-compressed']")
 if role=='A':t=t.replace("if charset is not None and(type(charset)is not str or charset.lower()not in codecs):","if charset is not None:").replace('length>2**20','length>40*2**20').replace("codec='utf-8'if charset is None else codecs[charset.lower()],charset_assumed=charset is None","codec=None,charset_assumed=None")
 else:t=t.replace('if charset is not None and charset not in codecmap:','if charset is not None:').replace('length>1048576','length>41943040').replace("'codec':'utf-8'if charset is None else codecmap[charset],'charset_assumed':charset is None","'codec':None,'charset_assumed':None")
 emit(old,'tools/E1007_headers_'+role+'.py',t)
for oldname in ['E1003_io.py','E1003_request.py','E1003_source_controller.py','authorize_E1003_call.py','issue_E1003_launch_permit.py']:
 old='tools/'+oldname;t=get(old).replace('E1003','E1007')
 if oldname=='E1003_request.py':t=t.replace('tools.E977_headers_A','tools.E1007_headers_A').replace('read(2**20+1)','read(40*2**20+1)').replace('len(body)>2**20','len(body)>40*2**20').replace('len(partial)<=2**20+1','len(partial)<=40*2**20+1')
 if oldname=='E1003_source_controller.py':t=t.replace('seconds=50','seconds=120').replace('seconds==50','seconds==120')
 emit(old,'tools/'+oldname.replace('E1003','E1007'),t)
for role in ['A','B']:
 old='tools/E1004_packet_'+role+'.py';t=get(old).replace('E1004','E1007').replace('tools.E977_headers_'+role,'tools.E1007_headers_'+role)
 if role=='A':t=t.replace("'complete_entity_SHA256',2**20)","'complete_entity_SHA256',40*2**20)").replace("'partial_entity_SHA256',2**20+1)","'partial_entity_SHA256',40*2**20+1)").replace("p['partial_entity_bytes']!=2**20+1","p['partial_entity_bytes']!=40*2**20+1").replace("parse((root/'entity.bin').read_bytes())","(root/'entity.bin').read_bytes()")
 else:t=t.replace("'complete_entity_bytes',1048576)","'complete_entity_bytes',41943040)").replace("'partial_entity_bytes',1048577)","'partial_entity_bytes',41943041)").replace("x['partial_entity_bytes']!=1048577","x['partial_entity_bytes']!=41943041").replace("decode((file.parent/'entity.bin').read_bytes())","(file.parent/'entity.bin').read_bytes()")
 emit(old,'tools/E1007_packet_'+role+'.py',t)
for role in ['A','B']:
 old='tools/E981_zip_'+role+'.py';t=get(old);lines=t.splitlines();out=[];skip=False
 for line in lines:
  if line.startswith('def inspect_zip('):line='def inspect_zip(raw):'
  if line.startswith(' if type(ids)')or line.startswith(' for value in ids:'):skip=True;continue
  if skip:
   if line.startswith('  '):continue
   skip=False
  if line.startswith(' by_id={}')or line.startswith(' mapping=[];duplicates=[]'):break
  if line.lstrip().startswith('eligible=bool('):continue
  if ';candidate='in line:line=line.split(';candidate=',1)[0]
  line=line.replace('len(raw)>2**20','len(raw)>40*2**20').replace('len(raw)>1048576','len(raw)>41943040').replace('count>256','count>65534')
  line=line.replace(',eligible_literal_text_candidate=eligible','').replace(',eligible_literal_text_candidate=candidate','')
  line=line.replace('original_name_bytes=len(namebytes),','original_name_bytes=len(namebytes),original_name_hex=namebytes.hex(),')
  out.append(line)
  if 'single bounded directory' in line:out.append(" if size>16*2**20:raise ValueError('central directory byte cap')")
  if "raise ValueError('EOCD contract')"in line:out.append(" if cdsize>16777216:raise ValueError('central directory cap')")
 t='\n'.join(out)+'\n'
 if role=='A':
  t+=" counts=collections.Counter(r['name']for r in rows);duplicates=sum(n>1 for n in counts.values());size_cd=size;offset_cd=offset;comment=raw[end+22:]\n"
 else:
  t+=" names=sorted(r['name']for r in rows);duplicates=0;j=0\n while j<len(names):\n  k=j+1\n  while k<len(names)and names[k]==names[j]:k+=1\n  if k-j>1:duplicates+=1\n  j=k\n size_cd=cdsize;offset_cd=cdoffset;comment=raw[end+22:]\n"
 t+=" total=sum(r['reported_uncompressed_bytes']for r in rows)\n if total>512*2**20:raise ValueError('reported total cap; no decompression')\n return dict(directory_member_count=len(rows),central_directory_bytes=size_cd,central_directory_offset=offset_cd,EOCD_offset=end,archive_comment_bytes=len(comment),archive_comment_SHA256=hashlib.sha256(comment).hexdigest(),members=rows,all_derived_members_UTF8_SHA256=hashlib.sha256(__import__('json').dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),duplicate_member_name_groups_count=duplicates,advertised_total_uncompressed_bytes=total,reported_member_CRCs_not_verified=True,member_payload_decompressions=0,no_semantic_or_producer_identity_inferred=True)\n"
 emit(old,'tools/E1007_zip_'+role+'.py',t)
for name in ['prepare_E1004_reading.py','record_E1004_reading.py']:
 old='tools/'+name;emit(old,'tools/'+name.replace('E1004','E1007'),get(old).replace('E1004','E1007'))
write('data/metadata/E1007_framework_preparation.json',dict(utc=now(),old_frozen_component_bindings=bindings,before_actual_source=True,changes=['binary MIME/absent charset and 40MiB body cap','two existing source slots; controller120s','packet returns opaque bytes; JSON only for private packet','ZIP32 cap65534/16MiB/512MiB, exact raw filename hex, no IDs/text selection, scalable duplicate counting','all old code untouched'],no_member_open_or_decompression=True))
print('E1007 binary source/packet and directory contexts prepared; originals preserved.')

import hashlib
from tools import E1010_io as io
from tools.E1010_problem import validate,after,exact_name
from tools.E1010_selection_B import load
from tools.E1007_zip_B import inspect_zip
from tools.E1010_local_B import inspect as local
from tools.E1010_PNG_B import inspect as PNG
from tools.E1010_document_B import inspect as document
from tools.E1010_crc_B import crc32
from tools.E1010_native import run
def project(p,out,owned=False):
 validate(p,out,owned);chosen=load(p['inputs']['B'],p['selection_logical_SHA256']);source=[];directories=[]
 for descriptor in p['archives']:
  binary=io.local(descriptor['path']).read_bytes();listing=inspect_zip(binary)
  if listing['directory_member_count']!=descriptor['expected_directory_count']or listing['all_derived_members_UTF8_SHA256']!=descriptor['expected_derived_metadata_SHA256']:raise ValueError('full frozen directory')
  source.append(binary);directories.append(listing)
 pending=[]
 for s in chosen:
  for slot in (0,1):
   index=s[('image_index','stroke_index')[slot]];name=exact_name(s['key'],slot)
   if any(ch in name for ch in ('*','?','[',']')):raise ValueError('unsupported literal native name; no payload opened')
   if index not in range(len(directories[slot]['members'])):raise ValueError('member index')
   row=directories[slot]['members'][index]
   tests=[row['name']==name,row['safe_relative_path'],not row['directory_by_name'],not row['directory_by_attr'],not row['reported_symlink'],not row['reported_special_file'],row['compression_supported'],not row['UnicodePath_extra_present'],row['reported_uncompressed_bytes']<=65536]
   if not all(tests):raise ValueError('ordinary exact selected source')
   proof=local(source[slot],row,directories[slot]['central_directory_offset']);pending.append((s['ordinal'],slot,row,proof))
 io.local(out).mkdir(parents=True,exist_ok=False);records=[];files=[];total=0;doc=None
 for ordinal,slot,row,proof in pending:
  stem=out+'/'+str(ordinal).zfill(3)+'_'+str(slot);io.write(stem+'_intent.json',dict(utc=io.now(),ordinal=ordinal,slot=slot,source_member_index=row['index'],source_name_SHA256=row['original_name_SHA256'],exact_preflight_passed=True))
  command=[p['native_executable'],'-xOf',str(io.local(p['archives'][slot]['path'])),'--',row['name']];t=run(command,stem,p['member_cap'],p['native_stderr_cap'],p['native_seconds']);file=t['stdout']['path'];raw=io.local(file).read_bytes();n=len(raw);crc=crc32(raw);digest=hashlib.sha256(raw).hexdigest();ok=t['child_ended']and not t['timeout']and t['returncode']==0 and not t['stdout_overflow']and not t['stderr_overflow']and not t['capture_errors']and total+n<=p['total_member_cap'];matching=n==row['reported_uncompressed_bytes']and crc==row['reported_CRC32']
  io.write(stem+'_byte_receipt.json',dict(utc=io.now(),status='COMPLETE'if ok else'INCOMPLETE_DECODER_OR_CONTRACT_REFUSAL',retained_bytes=n,retained_SHA256=digest,retained_CRC32=crc,complete_EOF_size_CRC_verified=bool(ok and matching),source_member_index=row['index'],ordinal=ordinal,slot=slot))
  if not ok:raise ValueError('bounded native decoder/size/CRC refusal')
  total+=n;png=PNG(raw)if slot==0 and matching else None
  if (ordinal,slot)==(0,1)and matching:doc=document(raw)
  records.append(dict(ordinal=ordinal,slot=slot,source_member_index=row['index'],source_name_SHA256=row['original_name_SHA256'],status='COMPLETE',measured_bytes=n,measured_CRC32=crc,measured_SHA256=digest,declared_uncompressed_bytes=row['reported_uncompressed_bytes'],declared_CRC32=row['reported_CRC32'],matches_declared_size_CRC=matching,local_metadata=proof,PNG=png,full_document=doc if(ordinal,slot)==(0,1)else None));files.append(dict(ordinal=ordinal,slot=slot,path=file,bytes=n,SHA256=digest))
 after(p);primary=all(r['matches_declared_size_CRC']for r in records);pngs=[r['PNG']for r in records if r['slot']==0];states=[v['prediction_pass']if v is not None else None for v in pngs]+[doc['eligible']if doc is not None else None]
 if not primary:secondary=None
 elif any(s is False for s in states):secondary=False
 elif any(s is None for s in states):secondary=None
 else:secondary=True
 metadata=dict(prediction_pass=primary,secondary_format_prediction_pass=secondary,complete_members=len(records),measured_total_bytes=total,PNG_conditions=[r['prediction_pass']if r is not None else None for r in pngs],PNG_IHDRs=[r['IHDR']if r is not None else None for r in pngs],full_document_status=None if doc is None else{k:v for k,v in doc.items()if k!='ASCII_document'},pixel_decodes=0,trajectory_interpretations=0,source_scope='EXACT16_FIXED_EXTERNAL_DEVELOPMENT_PILOT_MEMBERS_ONLY')
 return metadata,records,files,doc

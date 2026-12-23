import hashlib,binascii,zipfile,io as buffer
from tools import E1010_io as io
from tools.E1010_problem import validate,after,exact_name
from tools.E1010_selection_A import load
from tools.E1007_zip_A import inspect_zip
from tools.E1010_local_A import inspect as local
from tools.E1010_PNG_A import inspect as PNG
from tools.E1010_document_A import inspect as document
def project(p,out,owned=False):
 validate(p,out,owned);selected=load(p['inputs']['A'],p['selection_logical_SHA256']);raws=[];dirs=[]
 for d in p['archives']:
  raw=io.local(d['path']).read_bytes();v=inspect_zip(raw)
  if v['directory_member_count']!=d['expected_directory_count']or v['all_derived_members_UTF8_SHA256']!=d['expected_derived_metadata_SHA256']:raise ValueError('complete directory identity')
  raws.append(raw);dirs.append(v)
 work=[]
 for s in selected:
  for slot in [0,1]:
   index=s['image_index'if slot==0 else'stroke_index'];name=exact_name(s['key'],slot)
   if any(c in '*?[]'for c in name):raise ValueError('unsupported literal native name; no payload opened')
   if index>=len(dirs[slot]['members']):raise ValueError('selected source member index')
   row=dirs[slot]['members'][index]
   if row['name']!=name or not row['safe_relative_path']or row['directory_by_name']or row['directory_by_attr']or row['reported_symlink']or row['reported_special_file']or not row['compression_supported']or row['UnicodePath_extra_present']or row['reported_uncompressed_bytes']>p['member_cap']:raise ValueError('fixed ordinary selected member')
   proof=local(raws[slot],row,dirs[slot]['central_directory_offset']);work.append((s['ordinal'],slot,row,proof))
 io.local(out).mkdir(parents=True,exist_ok=False);records=[];files=[];total=0;doc=None
 with zipfile.ZipFile(buffer.BytesIO(raws[0]))as imagezip,zipfile.ZipFile(buffer.BytesIO(raws[1]))as strokezip:
  containers=[imagezip,strokezip];infos=[v.infolist()for v in containers]
  for ordinal,slot,row,proof in work:
   stem=out+'/'+str(ordinal).zfill(3)+'_'+str(slot);path=stem+'.bin';io.write(stem+'_intent.json',dict(utc=io.now(),ordinal=ordinal,slot=slot,source_member_index=row['index'],source_name_SHA256=row['original_name_SHA256'],exact_preflight_passed=True));n=0;crc=0;digest=hashlib.sha256();complete=False;matching=None
   try:
    with containers[slot].open(infos[slot][row['index']],'r')as src,io.local(path).open('xb')as dst:
     while True:
      chunk=src.read(min(8192,p['member_cap']-n+1))
      if not chunk:break
      dst.write(chunk);n+=len(chunk);crc=binascii.crc32(chunk,crc);digest.update(chunk)
      if n>p['member_cap']or total+n>p['total_member_cap']:raise ValueError('measured member/total bound')
    complete=True;matching=n==row['reported_uncompressed_bytes']and crc==row['reported_CRC32']
   finally:io.write(stem+'_byte_receipt.json',dict(utc=io.now(),status='COMPLETE'if complete else'INCOMPLETE_DECODER_OR_CONTRACT_REFUSAL',retained_bytes=n,retained_SHA256=digest.hexdigest(),retained_CRC32=crc,complete_EOF_size_CRC_verified=bool(complete and matching),source_member_index=row['index'],ordinal=ordinal,slot=slot))
   total+=n;raw=io.local(path).read_bytes();png=PNG(raw)if slot==0 and matching else None
   if ordinal==0 and slot==1 and matching:doc=document(raw)
   record=dict(ordinal=ordinal,slot=slot,source_member_index=row['index'],source_name_SHA256=row['original_name_SHA256'],status='COMPLETE',measured_bytes=n,measured_CRC32=crc,measured_SHA256=digest.hexdigest(),declared_uncompressed_bytes=row['reported_uncompressed_bytes'],declared_CRC32=row['reported_CRC32'],matches_declared_size_CRC=matching,local_metadata=proof,PNG=png,full_document=doc if ordinal==0 and slot==1 else None);records.append(record);files.append(dict(ordinal=ordinal,slot=slot,path=path,bytes=n,SHA256=digest.hexdigest()))
 after(p);primary=all(r['matches_declared_size_CRC']for r in records);pngs=[r['PNG']for r in records if r['slot']==0];conditions=[r['prediction_pass']if r is not None else None for r in pngs]+[doc['eligible']if doc is not None else None];secondary=None if not primary else False if False in conditions else None if None in conditions else True
 metadata=dict(prediction_pass=primary,secondary_format_prediction_pass=secondary,complete_members=len(records),measured_total_bytes=total,PNG_conditions=[r['prediction_pass']if r is not None else None for r in pngs],PNG_IHDRs=[r['IHDR']if r is not None else None for r in pngs],full_document_status=None if doc is None else{k:v for k,v in doc.items()if k!='ASCII_document'},pixel_decodes=0,trajectory_interpretations=0,source_scope='EXACT16_FIXED_EXTERNAL_DEVELOPMENT_PILOT_MEMBERS_ONLY')
 return metadata,records,files,doc

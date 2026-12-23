import gzip,json,hashlib
from tools import E993_io as io
from tools.E991_qualification_helpers import record,rows_for,problem as original,encode
from tools.E991_calibration_A import analyse
from tools.E991_ledger_io import canonical
def digest(x):return hashlib.sha256(x.encode()).hexdigest()
def numeric(r,ordinal):
 accepted=r['status']=='accepted'
 return dict(ordinal=ordinal,record_id_SHA256=digest(r['record_id']),source_path_SHA256=digest(r['source_path']),source_byte_start=r['byte_start'],source_byte_end=r['byte_end'],decision=r['status'],original_class=r.get('class'),reason_SHA256=None if r['reason']is None else digest(r['reason']),source_flags_SHA256=hashlib.sha256(canonical(r['source_flags'])).hexdigest(),reading_hashes={k:digest(r[k])for k in ['facs','dipl']}if accepted else None,calibration=analyse(r['facs'],r['dipl'],r['outside_chunks'],[[v['facs']['text'],v['dipl']['text']]for v in r['spans']])if accepted else None)

def problem(folder,kind='positive',records=None):
 rows=rows_for(kind)if records is None else records
 if kind=='histogram':rows=[record(['',''],[['a','b']])]
 if kind=='order':rows=[record(['',''],[['ab','ba']])]
 base=original(folder,kind,records=rows);refs={};numbers=[numeric(r,i)for i,r in enumerate(rows)];decoded=encode(numbers);raw=gzip.compress(decoded,mtime=0)
 for role in ['producer','reference']:
  path=folder+'/'+role+'_numeric.jsonl.gz';io.local(path).open('xb').write(raw);refs[role]=dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),decoded_bytes=len(decoded),decoded_sha256=hashlib.sha256(decoded).hexdigest(),records=len(rows))
 return dict(version='E993_CHARACTER_COUNT_CERTIFICATE_V1',base_source_spec=base,reference_ledgers=refs,projection_scalar_cap=4096,ledger_cap=96*2**20,no_source_text_or_character_count_table_output=True)

def rewrite(s,index,raw):
 descriptors=[s['base_source_spec']['sources'][index]]if index<2 else list(s['reference_ledgers'].values())
 for v in descriptors:
  io.local(v['path']).write_bytes(raw);v.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
  if index==2:
   try:decoded=gzip.decompress(raw)
   except(OSError,EOFError):continue
   v.update(decoded_bytes=len(decoded),decoded_sha256=hashlib.sha256(decoded).hexdigest(),records=decoded.count(b'\n'))

def inputs(folder,kind='positive'):
 s=problem(folder,kind);source=folder+'/source.json';config=folder+'/config.json';out=folder+'/run';dest=folder+'/final.json';io.write(source,s);io.write(config,dict(version='E993_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));return config,source,out,dest

def fresh(config,stem,good=True,fault=''):
 command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/final_E993.py','--owned',config]+([fault]if fault else[]);t=io.owned(command,stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==good;return t

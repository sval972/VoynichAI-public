import re,hashlib,json
from pathlib import Path
from tools.E844_io import read,sha,local,scalar

def canonical(s):return re.sub('[-_.]+','-',s).lower()
def digest(value):return hashlib.sha256(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')).hexdigest()

def load_actual(mode):
 reg=read('data/metadata/E868_preregistration.json');registry=[];old=read(reg['archive_source_records'][0]);new=read(reg['archive_source_records'][1]);assert old['P0']==new['P0']=='PASS_SCOPED_PROVENANCE' and new['P1']=='SIX_ARCHIVE_RECORD_INTEGRITIES' and new['P2']=='SIX_EMBEDDED_IDENTITIES_ONLY'
 blocks=[(reg['archive_source_records'][0],old['projection']['metadata']['METADATA'])]+[(reg['archive_source_records'][1],row['metadata']['headers']['METADATA']) for row in new['projection']]
 for source,block in blocks:
  h=block['headers'];assert len(h['Name'])==len(h['Version'])==1
  registry.append(dict(name=canonical(h['Name'][0]),version=h['Version'][0],tier=0,kind='AVAILABLE_ARCHIVE_NOT_INSTALLED',source=source,source_SHA256=sha(source),headers={k:h[k] for k in ['Name','Version','Requires-Python','Requires-Dist']},presence={k:block['header_presence'][k] for k in ['Name','Version','Requires-Python','Requires-Dist']}))
 assert [r['name'] for r in registry]==reg['seeds']
 if mode=='producer':
  from email.parser import Parser
  parse=lambda text:Parser().parsestr(text,headersonly=True)
 else:
  from email.parser import HeaderParser
  parse=lambda text:HeaderParser().parsestr(text)
 for site in read(reg['candidate_inventory'])['sites']:
  for row in site['selected_records']:
   assert sha(row['raw_copy'])==row['raw_copy_SHA256'] and hashlib.sha256(Path(row['source']).read_bytes()).hexdigest()==row['source_SHA256'];raw=local(row['raw_copy']).read_bytes();assert len(raw)<=2097152;message=parse(scalar(raw.decode('utf8',errors='strict')));h={k:message.get_all(k,[]) for k in ['Name','Version','Requires-Python','Requires-Dist']};assert h['Name']==[row['literal_name']] and h['Version']==[row['version']]
   registry.append(dict(name=row['name'],version=row['version'],tier=site['prospective_order']+1,kind='EXISTING_DISTRIBUTION_CLAIM_NOT_FULL_PAYLOAD_ATTESTATION',source=row['raw_copy'],source_SHA256=sha(row['raw_copy']),headers=h,presence={k:k in message for k in h}))
 return dict(environment=read(reg['target_environment'])['environment'],registry=registry,seeds=reg['seeds'])

def validate(data):
 if not (type(data)is dict and set(data)=={'environment','registry','seeds'} and type(data['environment'])is dict and type(data['registry'])is list and len(data['registry'])<=128 and type(data['seeds'])is list and len(data['seeds'])<=64):raise ValueError('input schema/count bounds')
 keys={'implementation_name','implementation_version','os_name','platform_machine','platform_python_implementation','platform_release','platform_system','platform_version','python_full_version','python_version','sys_platform','extra'}
 if not (set(data['environment'])==keys and all(type(x)is str for x in data['environment'].values()) and data['environment']['extra']==''):raise ValueError('complete explicit environment required')
 if not all(type(x)is str and x==canonical(x) for x in data['seeds']):raise ValueError('canonical seed names')
 for row in data['registry']:
  if not (type(row['name'])is str and row['name']==canonical(row['name']) and type(row['version'])is str and 0<len(row['version'])<=256 and type(row['tier'])is int and 0<=row['tier']<=3):raise ValueError('registry identity/tier')
  if not (set(row['headers'])==set(row['presence'])=={'Name','Version','Requires-Python','Requires-Dist'}):raise ValueError('header schema')
  for k,values in row['headers'].items():
   if not (type(values)is list and len(values)<=2048 and all(type(s)is str and len(s)<=4096 for s in values) and type(row['presence'][k])is bool):raise ValueError('header/input row bounds')
 return data

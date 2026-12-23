"""Candidate image annotations retain overlapping ambiguity; they are not OCR labels."""
import re
from .line_support import validate_box
ROLES={'target-line-vicinity','neighbor-line-contamination','drawing-interruption','uncertain-boundary-vicinity','clipping-uncertainty'}
TOP={'schema_version','source','crop','witnesses','regions','attribution','certified_image_labels','masking_allowed'}
def validate_annotation(a):
 if set(a)!=TOP or a['schema_version']!='voynich-candidate-geometry-1':raise ValueError('schema/fields mismatch')
 if a['attribution']!='primed-assistant' or a['certified_image_labels'] is not False or a['masking_allowed'] is not False:raise ValueError('uncertainty policy violation')
 s=a['source'];required={'path','sha256','dimensions','folio_group','split'}
 if set(s)!=required or s['split']!='train' or s['folio_group'] not in {'f15','f16'}:raise ValueError('unapproved exposure/source')
 if not re.fullmatch('[0-9a-f]{64}',s['sha256']) or len(s['dimensions'])!=2 or any(type(v)is not int or v<=0 for v in s['dimensions']):raise ValueError('source hash/dimensions')
 if set(a['crop'])!={'id','locus_id','box'}:raise ValueError('crop fields')
 b=validate_box(a['crop']['box'],s['dimensions']);x0,y0,x1,y1=b
 if len(a['witnesses'])!=2 or {w['source_id'] for w in a['witnesses']}!={'IT','ZL'}:raise ValueError('both witnesses required')
 for w in a['witnesses']:
  if set(w)!={'source_id','ledger_path','ledger_sha256','record_index','raw_source_lines','source_sha256'} or not re.fullmatch('[0-9a-f]{64}',w['ledger_sha256']) or not re.fullmatch('[0-9a-f]{64}',w['source_sha256']):raise ValueError('witness fields/hash')
  if type(w['record_index'])is not int or w['record_index']<0:raise ValueError('witness index')
 ids=[];roles=[]
 for r in a['regions']:
  if set(r)!={'id','role','box','status','note'} or r['role'] not in ROLES or r['status']!='candidate' or not r['note']:raise ValueError('region role/status')
  rb=validate_box(r['box'],s['dimensions'])
  if not(x0<=rb[0]<rb[2]<=x1 and y0<=rb[1]<rb[3]<=y1):raise ValueError('region outside selected crop')
  ids.append(r['id']);roles.append(r['role'])
 if len(ids)!=len(set(ids)) or roles.count('target-line-vicinity')!=1 or not any(x!='target-line-vicinity' for x in roles):raise ValueError('IDs/uncertainty required')
 return True

def region_local_box(region,crop):
 x0,y0,_,_=crop['box'];a,b,c,d=region['box'];return [a-x0,b-y0,c-x0,d-y0]
"""Known container truth and two separately implemented prior-identity gates."""
from pathlib import Path
import json,hashlib,copy
from pypdf import PdfWriter
from tools import E841_geometry as p,E841_reference as q,audit_E841 as audit
from tools.E841_source_identity import verify_prior
from tools.decide_E841 import decide
def extra(root):
 root=Path(root);cases=[];source=None
 for n in [36,37,38]:
  w=PdfWriter()
  for _ in range(n):w.add_blank_page(width=100,height=140)
  path=root/f'count_{n}.pdf'
  with path.open('xb') as f:w.write(f)
  values=[]
  for fn in [p.geometry,q.geometry]:
   try:values.append(fn(path))
   except ValueError:values.append('REJECT')
  assert values[0]==values[1] and (values[0]!='REJECT')==(n==37);cases.append('known-pagecount-'+str(n))
  if n==37:source=path
 saved=audit.R
 for mode in ['valid','bad_hash','wrong_source','wrong_status','escape']:
  folder=root/('identity_'+mode);(folder/'data/metadata').mkdir(parents=True);(folder/'source.pdf').write_bytes(source.read_bytes());h=hashlib.sha256(source.read_bytes()).hexdigest()
  pa=dict(P0='PASS_SCOPED_PROVENANCE',source_sha256=h,printed_identity=dict(status='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY'),SYNTHETIC=True);raw=json.dumps(pa).encode();(folder/'prior.json').write_bytes(raw)
  prior=dict(audit_path='prior.json',audit_sha256=hashlib.sha256(raw).hexdigest(),source_sha256=h,status='PRINTED_TITLE_AUTHOR_AGREEMENT_ONLY',scope='SYNTHETIC_NOT_HISTORICAL')
  if mode=='bad_hash':prior['audit_sha256']='0'*64
  elif mode=='wrong_source':prior['source_sha256']='f'*64
  elif mode=='wrong_status':prior['status']='UNKNOWN'
  elif mode=='escape':prior['audit_path']='../outside.json'
  reg=dict(source_path='source.pdf',source_sha256=h,fixed_PDF_pages=list(range(25,31)),DPI=144,prior_identity=prior,bindings={})
  for name,value in [('preregistration',reg),('code_freeze',dict(bindings={},runtime_files=[]))]:(folder/'data/metadata'/str('E841_'+name+'.json')).write_text(json.dumps(value))
  values=[];audit.R=folder
  try:
   for fn in [lambda:verify_prior(folder,reg),lambda:audit.frozen()]:
    try:fn();values.append('PASS')
    except AssertionError:values.append('REJECT')
   assert values==(['PASS','PASS'] if mode=='valid' else ['REJECT','REJECT']),(mode,values)
  finally:audit.R=saved
  cases.append('prior-identity-'+mode)
 fields={k:None for k in ['EVENT_DEFINITION','REFERENCE_DISTRIBUTION','SELECTION_POLICY','ALTERNATIVE_OR_LIMITATION']};out=decide([],fields,True,{'SYNTHETIC':True});assert out['P1']=='METHOD_RECORDS_PARTIAL_OR_UNKNOWN' and out['P2']=='PARTIAL' and out['source_identity_reference']=={'SYNTHETIC':True};cases.append('actual-decision-reuses-bound-reference')
 return cases

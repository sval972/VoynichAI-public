from email.parser import HeaderParser
from hashlib import sha256
from tools.LR154_reference import check_scalars

def canonical(text):
 pieces=[];current=''
 for c in text.lower()+'-':
  if c in '._-':
   if current:pieces.append(current);current=''
  else:current+=c
 return '-'.join(pieces)

def tags(values):
 alltags=[];alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_'
 for value in values:
  pieces=value.split('-')
  if len(pieces)!=3:return [],False
  groups=[v.split('.') for v in pieces]
  if any(not a or any(c not in alpha for c in a) for group in groups for a in group):return [],False
  for interpreter in groups[0]:
   for abi in groups[1]:
    for platform in groups[2]:alltags.append((interpreter.lower(),abi.lower(),platform.lower()))
 return sorted(set(alltags)),bool(alltags) and len(alltags)==len(set(alltags))

def inspect(blobs,profile):
 dist=profile['distribution_directory'];out={};fields={'METADATA':['Name','Version','Requires-Python','Requires-Dist','License','License-Expression','License-File','Classifier'],'WHEEL':['Wheel-Version','Root-Is-Purelib','Tag','Generator']}
 for kind,keys in fields.items():
  raw=blobs.get(dist+'/'+kind)
  if raw is None or len(raw)>2**16:raise ValueError('metadata member bound')
  message=HeaderParser().parsestr(check_scalars(raw.decode('utf-8',errors='strict')));headers={k:message.get_all(k,[]) for k in keys}
  for values in headers.values():
   if len(values)>128 or any(type(v)!=str or len(v)>4096 for v in values):raise ValueError('header bounds')
  out[kind]={'headers':headers,'header_presence':{k:k in message for k in keys},'bytes':len(raw),'SHA256':sha256(raw).hexdigest(),'parser_normalization_not_byte_verbatim':True,'description_body_not_reviewed':True}
 m=out['METADATA']['headers'];w=out['WHEEL']['headers'];actual,unique=tags(w['Tag']);expected,_=tags(['-'.join(profile['filename_tag_components'])]);alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';valid_name=False
 if len(m['Name'])==1:
  n=m['Name'][0];valid_name=bool(n) and n[0]in alpha and n[-1]in alpha and all(c in alpha+'._-' for c in n) and canonical(n)==canonical(profile['expected_name'])
 conditions={'name':valid_name,'version':m['Version']==[profile['expected_version']],'wheel_version':w['Wheel-Version']==['1.0'],'root_is_purelib':w['Root-Is-Purelib']in (['true'],['false']),'tag_set':unique and actual==expected}
 deps=profile['source_requires_dist'];python=profile['source_requires_python'];relation=('SOURCE_NULL_EMBEDDED_ABSENT' if not m['Requires-Dist'] else 'SOURCE_NULL_EMBEDDED_PRESENT') if deps is None else ('EXACT_LITERAL_LIST' if deps==m['Requires-Dist'] else 'LITERAL_LIST_DIFFERENCE')
 comparisons={'requires_dist_source':deps,'requires_dist_embedded':m['Requires-Dist'],'requires_dist_literal_equal':None if deps is None else deps==m['Requires-Dist'],'requires_dist_relation':relation,'requires_python_source':python,'requires_python_embedded':m['Requires-Python'],'requires_python_literal_single_equal':python is not None and m['Requires-Python']==[python],'source_license_fields':profile['source_license_fields'],'source_license_classifiers':profile['source_license_classifiers'],'separate_witnesses_not_merged':True,'no_marker_specifier_evaluation':True}
 locators=[]
 for n,b in sorted(blobs.items()):
  base=n.split('/')[-1].upper()
  if n.startswith(dist+'/') and any(base==x or base.startswith(x+'.') for x in ('LICENSE','COPYING','NOTICE')):locators.append({'path':n,'bytes':len(b),'SHA256':sha256(b).hexdigest(),'body_semantically_unreviewed':True})
 return {'headers':out,'identity_conditions':conditions,'identity_all':all(conditions.values()),'expanded_wheel_tags':[list(t) for t in actual],'expected_filename_tags':[list(t) for t in expected],'comparisons':comparisons,'license_body_locators':locators,'no_license_body_or_code_semantic_review':True}

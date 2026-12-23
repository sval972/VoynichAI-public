import re,itertools,hashlib
from email.parser import Parser
from tools.E844_io import scalar
FIELDS={'METADATA':['Name','Version','Requires-Python','Requires-Dist','License','License-Expression','License-File','Classifier'],'WHEEL':['Wheel-Version','Root-Is-Purelib','Tag','Generator']}

def tags(values):
 result=[]
 for value in values:
  parts=value.split('-')
  if len(parts)!=3 or any(not part or any(re.fullmatch('[A-Za-z0-9_]+',atom)is None for atom in part.split('.')) for part in parts):return [],False
  result.extend(itertools.product(*[[a.lower() for a in part.split('.')] for part in parts]))
 return sorted(set(result)),len(result)==len(set(result)) and bool(result)

def canonical(s):return re.sub('[-_.]+','-',s).lower()

def inspect(blobs,profile):
 dist=profile['distribution_directory'];out={}
 for kind,fields in FIELDS.items():
  raw=blobs.get(dist+'/'+kind)
  if raw is None or len(raw)>65536:raise ValueError('required metadata member bound')
  text=scalar(raw.decode('utf8',errors='strict'));msg=Parser().parsestr(text,headersonly=True);headers={k:msg.get_all(k,[]) for k in fields}
  if any(len(v)>128 or any(type(s)is not str or len(s)>4096 for s in v) for v in headers.values()):raise ValueError('header bounds')
  out[kind]=dict(headers=headers,header_presence={k:k in msg for k in fields},bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),parser_normalization_not_byte_verbatim=True,description_body_not_reviewed=True)
 m=out['METADATA']['headers'];w=out['WHEEL']['headers'];actual,unique=tags(w['Tag']);expected,_=tags(['-'.join(profile['filename_tag_components'])]);name_ok=len(m['Name'])==1 and re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9_.-]*[A-Za-z0-9])?',m['Name'][0])is not None and canonical(m['Name'][0])==canonical(profile['expected_name'])
 conditions=dict(name=name_ok,version=m['Version']==[profile['expected_version']],wheel_version=w['Wheel-Version']==['1.0'],root_is_purelib=w['Root-Is-Purelib']in [['true'],['false']],tag_set=unique and actual==expected)
 source_deps=profile['source_requires_dist'];source_python=profile['source_requires_python'];comparisons=dict(requires_dist_source=source_deps,requires_dist_embedded=m['Requires-Dist'],requires_dist_literal_equal=None if source_deps is None else source_deps==m['Requires-Dist'],requires_dist_relation='SOURCE_NULL_EMBEDDED_ABSENT' if source_deps is None and not m['Requires-Dist'] else 'SOURCE_NULL_EMBEDDED_PRESENT' if source_deps is None else 'EXACT_LITERAL_LIST' if source_deps==m['Requires-Dist'] else 'LITERAL_LIST_DIFFERENCE',requires_python_source=source_python,requires_python_embedded=m['Requires-Python'],requires_python_literal_single_equal=source_python is not None and m['Requires-Python']==[source_python],source_license_fields=profile['source_license_fields'],source_license_classifiers=profile['source_license_classifiers'],separate_witnesses_not_merged=True,no_marker_specifier_evaluation=True)
 locators=[dict(path=n,bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),body_semantically_unreviewed=True) for n,b in sorted(blobs.items()) if n.startswith(dist+'/') and any(n.rsplit('/',1)[-1].upper()==x or n.rsplit('/',1)[-1].upper().startswith(x+'.') for x in ['LICENSE','COPYING','NOTICE'])]
 return dict(headers=out,identity_conditions=conditions,identity_all=all(conditions.values()),expanded_wheel_tags=[list(t) for t in actual],expected_filename_tags=[list(t) for t in expected],comparisons=comparisons,license_body_locators=locators,no_license_body_or_code_semantic_review=True)

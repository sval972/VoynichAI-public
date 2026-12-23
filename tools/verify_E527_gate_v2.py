from pathlib import Path
import sys,tarfile,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E527_preregistration_v2.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E527_output_binding_v2.json')['bindings']);o=Path('results/E527/v2');member=load('results/E526/v1/schema_prefix_metadata.json')['selected_member']
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile(member)
 with f:raw=f.read(16777217)
assert len(raw)<=16777216;matches=list(re.finditer(rb'^COPY (?:public\.)?digipal_image \(([^\r\n]+)\) FROM stdin;\r?\n(.*?)^\\\.\r?$',raw,re.MULTILINE|re.DOTALL));assert len(matches)==1;m=matches[0];names=m.group(1).decode('ascii').split(', ');index={c:names.index(c) for c in p['projected_columns']};projected=load(o/'image_identity_metadata_projection.json');expected=[]
def decode(rawfield):
 if rawfield==b'\\N':return None
 def replacement(match):
  s=match.group(1)
  if re.fullmatch(b'[0-7]{1,3}',s):return bytes([int(s,8)])
  if re.fullmatch(b'x[0-9a-fA-F]{1,2}',s):return bytes([int(s[1:],16)])
  return {b'b':b'\b',b'f':b'\f',b'n':b'\n',b'r':b'\r',b't':b'\t',b'v':b'\v'}.get(s,s)
 return re.sub(rb'\\([0-7]{1,3}|x[0-9a-fA-F]{1,2}|.)',replacement,rawfield).decode('utf8')
offset=m.start(2);line_number=raw[:offset].count(b'\n')+1
for row in m.group(2).splitlines(keepends=True):
 data=row.rstrip(b'\r\n');fields=data.split(b'\t');assert len(fields)==len(names);expected.append(dict(source_line_ordinal=line_number,fields={c:decode(fields[j]) for c,j in index.items()}));line_number+=1
assert projected['rows']==expected;split=load('data/metadata/folio_split.json');saved=load(o/'all_image_metadata_dispositions.json');assert len(saved)==len(expected)
for original,result in zip(expected,saved):
 meta=original['fields'];gate=result['gate'];assert result['source_line_ordinal']==original['source_line_ordinal'] and gate['source_metadata']==meta;labels=[];reason=None
 if any(meta.get(c) is None or re.fullmatch('[1-9][0-9]*',meta[c]) is None for c in ['id','width','height']):reason='MISSING_OR_NONPOSITIVE_ID_DIMENSIONS'
 if not reason and meta.get('locus'):
  label=meta['locus']
  if re.fullmatch('f?[1-9][0-9]*[rv](?:[1-9][0-9]*)?',label) is None:reason='UNSUPPORTED_LOCUS'
  else:labels.append(label if label[0]=='f' else 'f'+label)
 if not reason and (meta.get('folio_number') or meta.get('folio_side')):
  number=meta.get('folio_number');side=meta.get('folio_side')
  if not number or side not in ['r','v'] or re.fullmatch('f?[1-9][0-9]*',number) is None:reason='UNSUPPORTED_OR_INCOMPLETE_NUMBER_SIDE'
  else:labels.append((number if number[0]=='f' else 'f'+number)+side)
 if not reason and not labels:reason='NO_EXPLICIT_IDENTITY'
 if not reason and any(label!=labels[0] for label in labels):reason='CONFLICTING_IDENTITY_FIELDS'
 if not reason:
  page=labels[0];found=[g for g,v in split.items() if page in v['pages']]
  if len(found)!=1:reason='UNKNOWN_OR_AMBIGUOUS_PAGE';assert gate['page']==page
  else:
   group=found[0];role=split[group]['split'];assert gate['page']==page and gate['folio_group']==group and gate['split']==role and gate['status']==('TRAIN_METADATA_CANDIDATE' if role=='train' else 'PROTECTED_METADATA_ONLY');reason='EXACT_EXISTING_SPLIT_LOOKUP'
 assert gate['reason']==reason
 if reason!='EXACT_EXISTING_SPLIT_LOOKUP':assert gate['status']=='NOT_READY_METADATA'
dump(o/'independent_projection_gate_audit.json',dict(status='pass',metadata_rows=len(expected),independent_regex_projection_and_escape_replacement=True,only_declared_columns_decoded=True,native_geometry_transcription_or_pixels_decoded=0))

from src.corpus.copy_text_projection import HEADER
diag=load("results/E527/v1/unsupported_header_diagnostic.json");assert HEADER.fullmatch(diag["header_ASCII"].encode("ascii")) is None

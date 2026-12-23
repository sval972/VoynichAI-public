from pathlib import Path
import sys,tarfile,base64
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.copy_text_projection import HEADER
p=load('data/metadata/E527_preregistration.json');verify_bindings(p['bindings']);member=load('results/E526/v1/schema_prefix_metadata.json')['selected_member'];target=Path('results/E527/v1/unsupported_header_diagnostic.json');assert not target.exists();active=False;result=None
with tarfile.open('data/raw/E526_annotation_package/project.tar.gz','r:gz') as archive:
 f=archive.extractfile(member)
 with f:
  for number,line in enumerate(f,1):
   value=line.rstrip(b'\r\n')
   if active:
    if value==b'\\.':active=False
    continue
   if value.startswith(b'COPY '):
    if HEADER.fullmatch(value) is None:result=dict(source_line_ordinal=number,header_ASCII=value.decode('ascii'),header_base64=base64.b64encode(value).decode('ascii'),data_rows_not_decoded=True);break
    active=True
assert result is not None;dump(target,result);print(result)

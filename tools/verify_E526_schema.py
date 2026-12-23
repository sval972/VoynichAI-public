from pathlib import Path,PurePosixPath
import sys,tarfile,hashlib,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E526_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E526_output_binding_v1.json')['bindings']);o=Path('results/E526/v1');source=load(o/'source_receipt.json');body=Path(source['raw_path']).read_bytes();assert len(body)==p['file']['size'] and 'md5:'+hashlib.md5(body).hexdigest()==p['file']['checksum'] and sha(source['raw_path'])==source['sha256'];saved=load(o/'member_header_inventory.json');records=[];logical=0;ready=True
with tarfile.open(source['raw_path'],'r:gz') as archive:
 for member in archive:
  kind='REGULAR' if member.isfile() else 'DIRECTORY' if member.isdir() else 'SYMLINK' if member.issym() else 'HARDLINK' if member.islnk() else 'UNSUPPORTED';name=member.name;path=PurePosixPath(name);allowed=bool(name) and not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name and kind in ['REGULAR','DIRECTORY'] and 0<=member.size<=134217728;logical+=member.size if member.isfile() else 0;records.append(dict(name=name,type=kind,size=member.size,allowed=allowed));ready=ready and allowed
  if len(records)>2000 or logical>134217728:ready=False;break
 assert records==saved['members'] and saved['declared_regular_bytes']==logical and saved['complete']==ready
 if (o/'schema_prefix_metadata.json').exists():
  selected=sorted([r['name'] for r in records if r['type']=='REGULAR' and PurePosixPath(r['name']).name=='archetype.sql'])[0];assert ready;f=archive.extractfile(selected)
  with f:head=f.read(524288)
  setup=b"SELECT pg_catalog.set_config('search_path', '', false);";probe=head.replace(setup,b' '*len(setup));matches=list(re.finditer(rb'\b(?:COPY|INSERT|UPDATE|DELETE|MERGE|EXECUTE|VALUES|SELECT)\b',probe,re.IGNORECASE|re.ASCII));stop=matches[0].start() if matches else len(head);expected=head[:stop];meta=load(o/'schema_prefix_metadata.json');assert (o/'safe_schema_prefix.sql').read_bytes()==expected and meta['prefix_bytes']==len(expected) and meta['source_offset']==stop and meta['selected_member']==selected and meta['prefix_sha256']==hashlib.sha256(expected).hexdigest();assert meta['table_names']==[v.decode('ascii') for v in re.findall(rb'CREATE TABLE\s+([A-Za-z0-9_."]+)\s*\(',expected,re.IGNORECASE)]
dump(o/'independent_header_prefix_audit.json',dict(status='pass',archive_bytes=len(body),member_headers=len(records),schema_prefix_only=True,shared_tar_parser_different_boundary_enumeration=True,no_SQL_rows_or_native_pixels_decoded=True,no_extraction_or_execution=True))

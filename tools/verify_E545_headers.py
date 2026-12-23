from pathlib import Path,PurePosixPath
import sys,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E545_header_output_binding.json')['bindings']);source=load('data/metadata/E545_verified_source_binding.json');verify_bindings(source['bindings']);out=Path('results/E545/v1');saved=load(out/'header_inventory.json')
if saved['status']!='COMPLETE_SAFE_HEADER_INVENTORY':dump(out/'independent_header_route_audit.json',dict(status='source_not_ready_refusal_preserved',producer_status=saved['status'],no_selected_file_access=True));raise SystemExit(0)
with tarfile.open(source['archive_path'],mode='r:gz') as archive:members=archive.getmembers()
assert len(members)==len(saved['headers'])<=p['max_members'];seen=set();total=0;routes={prefix+p['target']['image_metadata']['iipimage'] for prefix in ['', 'images/','digipal_project/','digipal_project/images/']};routes|={'./'+r for r in list(routes)};matches=[]
for index,(member,row) in enumerate(zip(members,saved['headers'])):
    kind='REGULAR' if member.isfile() else 'DIRECTORY' if member.isdir() else 'UNSUPPORTED';assert row==dict(index=index,name=member.name,kind=kind,size=member.size,type_code_hex=member.type.hex());name=member.name[2:] if member.name.startswith('./') else member.name;parts=PurePosixPath(name);assert name and not parts.is_absolute() and '..' not in parts.parts and '\\' not in name and ':' not in name and not any(ord(c)<32 or ord(c)==127 for c in name) and kind in ['REGULAR','DIRECTORY'] and 0<=member.size<=p['max_member_bytes'] and name not in seen;seen.add(name)
    if kind=='REGULAR':total+=member.size
    else:assert member.size==0
    if member.name in routes:matches.append(row)
assert total==saved['declared_regular_bytes']<=p['max_total_bytes'];selection=load(out/'target_route_readiness.json')['selection'];expected='EXACT_DECLARED_ROUTE_CANDIDATE' if len(matches)==1 else 'REFUSED_NO_EXACT_ROUTE' if not matches else 'REFUSED_MULTIPLE_EXACT_ROUTES';assert selection['status']==expected
if len(matches)==1:assert selection['member']==matches[0]
dump(out/'independent_header_route_audit.json',dict(status='pass_complete_metadata_inventory',effective_headers=len(members),declared_regular_bytes=total,exact_route_candidates=len(matches),shared_Python_tar_gzip_codec_disclosed=True,no_native_image_or_text_decode=True))

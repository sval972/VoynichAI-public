"""Independent raw ZIP32 central-directory parser; no zipfile/producer imports."""
from pathlib import Path
from datetime import datetime,timezone
import sys,struct,hashlib,ast,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','code_freeze_v2','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E737_'+name+'.json')['bindings'])
check_guard('E737_CORRIDOR_ARCHIVE_V2')
oldguard=load('logs/storage_resume_2026_10_03/E737_CORRIDOR_ARCHIVE_guard.json');assert oldguard['worker_returncode']==1 and not oldguard['storage_events'] and oldguard['stop_reason'] is None
assert not load('results/E737/v1/scientific_tests.json')['all_complete'] and load('results/E737/v2/scientific_tests.json')['all_complete'] and load('results/E737/v2/scientific_tests.json')['tests']==14
receipt=load('results/E737/v2/acquisition_receipt.json');assert receipt['qualified'] and receipt['get_attempts']==1 and receipt['status']==200 and receipt['member_content_reads']==0
body=Path('data/raw/external_methods/E737/v2/response_body.bin').read_bytes();assert len(body)==receipt['body_bytes'] and sha('data/raw/external_methods/E737/v2/response_body.bin')==receipt['sha256']
assert hashlib.md5(body).hexdigest()==receipt['md5']=='7434a89a2dbc5f87ad554f4e48f67983'
assert receipt['stream']['complete'] and receipt['stream']['unclassified_error_fragments_appended_to_entity'] is False
starts=[]
for pos in range(max(0,len(body)-65557),len(body)-21):
    if body[pos:pos+4]==b'PK\x05\x06' and pos+22+int.from_bytes(body[pos+20:pos+22],'little')==len(body):starts.append(pos)
assert len(starts)==1;eocd=starts[0];sig,disk,cdisk,countdisk,count,cdsize,cdoff,clen=struct.unpack_from('<4s4H2IH',body,eocd)
assert disk==cdisk==0 and countdisk==count and count<=1000 and cdoff+cdsize==eocd
pos=cdoff;rows=[];rawnames=[];total=0;seen=set()
for i in range(count):
    vals=struct.unpack_from('<4s6H3I5H2I',body,pos);sig,vmade,vneed,flags,method,tm,dt,crc,compressed,size,nlen,xlen,mlen,sdisk,iattr,eattr,offset=vals;assert sig==b'PK\x01\x02' and sdisk==0 and size!=0xffffffff and compressed!=0xffffffff and offset!=0xffffffff
    raw=body[pos+46:pos+46+nlen];name=raw.decode('utf8' if flags&0x800 else 'cp437');rawnames.append(name);pos+=46+nlen+xlen+mlen
    assert name and not name.startswith('/') and ':' not in name and chr(92) not in name and chr(0) not in name and all(p not in ('','..','.') for p in name.rstrip('/').split('/'))
    assert name.casefold() not in seen;seen.add(name.casefold());kind=(eattr>>16)&0xf000;isdir=name.endswith('/');assert kind in (0,0x8000,0x4000) and (kind!=0x4000 or isdir)
    total+=size;assert method in (0,8) and not flags&1 and size<=33554432 and total<=268435456 and size<=1000*max(1,compressed) and body[offset:offset+4]==b'PK\x03\x04'
    rows.append(dict(ordinal=i,path=name,uncompressed_size=size,compressed_size=compressed,crc32=f'{crc:08x}',compression=method,flags=flags,external_attributes=eattr,local_header_offset=offset,is_directory=isdir))
assert pos==cdoff+cdsize
inv=load('results/E737/v2/header_inventory.json');assert inv['entries']==rows and inv['total_declared_bytes']==total and inv['member_content_reads']==0
eligible=[]
for r in rows:
    name=r['path'];base=name.split('/')[-1];stem,suffix=(base.rsplit('.',1)[0],'.'+base.rsplit('.',1)[1].lower()) if '.' in base else (base,'')
    if not r['is_directory'] and suffix in ('','.md','.txt') and r['uncompressed_size']<=262144:eligible.append((len(name.split('/')),name,stem.upper()))
eligible.sort();selected=[]
for role,names,validation in [('ROOT_README',{'README'},False),('LICENSE',{'LICENSE','COPYING'},False),('VALIDATION_DOCUMENT',{'README','CRITERIA','VALIDATION'},True)]:
    choices=[r for r in eligible if r[2] in names and (not validation or 'validation' in [p.lower() for p in r[1].split('/')[:-1]]) and r[1] not in {r['path'] for r in selected}]
    if choices:selected.append(dict(role=role,path=choices[0][1],selection='SHALLOWEST_THEN_LITERAL_PATH'))
assert load('results/E737/v2/documentation_selection.json')['selected']==selected
for path in ['src/corpus/zip_header_inventory_v2.py','tools/run_E737_corridor_archive_v2.py']:
    tree=ast.parse(Path(path).read_text(encoding='utf8'))
    assert not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('read','open','extract','extractall','testzip') and isinstance(n.func.value,ast.Name) and n.func.value.id in ('z','archive') for n in ast.walk(tree))
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P1='PASS',P2='PASS',P3='PASS' if selected else 'NOT_READY_NO_DOCUMENT',GETs=1,body_bytes=len(body),archive_md5_matches_published=True,archive_sha256=receipt['sha256'],central_directory_entries=count,total_declared_uncompressed_bytes=total,documentation_selected=selected,member_content_reads=0,member_CRC_replay=False,producer_or_zipfile_imports=False,preacquisition_v1_failure_preserved=True,method='Raw EOCD/ZIP32 central-directory struct parser, raw path/type/size checks, independent documentation selection and no-member-read static inspection',no_native_truth_or_replication_claim=True)
p=Path('results/E737/v2/independent_audit.json');assert not p.exists();dump(p,out);print(out)

from pathlib import Path
import sys,tarfile,hashlib,struct
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E545_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E545_selected_output_binding.json')['bindings']);source=load('data/metadata/E545_verified_source_binding.json');verify_bindings(source['bindings']);out=Path('results/E545/v1');selected=load(out/'target_route_readiness.json')['selection']['member'];receipt=load(out/'selected_file_byte_receipt.json');path=Path(receipt['raw_path']);digest=hashlib.sha256();count=0
with tarfile.open(source['archive_path'],mode='r:gz') as archive:
    members=[member for member in archive.getmembers() if member.name==selected['name']];assert len(members)==1 and members[0].isfile() and members[0].size==selected['size']
    with archive.extractfile(members[0]) as stream,path.open('rb') as local:
        while True:
            block=stream.read(1048576)
            if not block:assert local.read(1)==b'';break
            assert local.read(len(block))==block;digest.update(block);count+=len(block)
assert count==receipt['bytes']==selected['size'] and digest.hexdigest()==receipt['sha256'];metadata=load(out/'selected_file_metadata_readiness.json');header=metadata['header'];scalar=False;tags={}
with path.open('rb') as f:
    prefix=f.read(16);order='<' if prefix[:2]==b'II' else '>' if prefix[:2]==b'MM' else None
    if order and struct.unpack_from(order+'H',prefix,2)[0]==42:
        offset=struct.unpack_from(order+'I',prefix,4)[0];assert offset<count;f.seek(offset);n=struct.unpack(order+'H',f.read(2))[0];assert n<=4096
        for _ in range(n):
            entry=f.read(12);tag,kind,num=struct.unpack_from(order+'HHI',entry)
            if tag in [256,257,274]:assert kind in [3,4] and num==1;tags[tag]=struct.unpack_from(order+('H' if kind==3 else 'I'),entry,8)[0]
        if 256 in tags and 257 in tags and header.get('format')!='JPEG':
            assert tags[256]==header.get('width') and tags[257]==header.get('height') and tags.get(274)==header.get('orientation_tag');scalar=True
dump(out/'independent_selected_file_audit.json',dict(status='pass_exact_selected_bytes_metadata_scope',selected_bytes=count,source_and_copy_SHA256=digest.hexdigest(),exact_member_name=selected['name'],classic_TIFF_dimension_orientation_scalars_checked=scalar,unsupported_header_parser_scope_preserved=not scalar,shared_tar_gzip_codec_disclosed=True,no_native_pixel_decode=True,physical_folio_frame_and_glyphs_unverified=True))

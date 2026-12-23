from pathlib import Path
import sys,tarfile,hashlib,struct
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E553_preregistration.json');verify_bindings(p['bindings']);b=load('data/metadata/E553_asset_stage_binding.json');verify_bindings(b['bindings']);verify_bindings(load('data/metadata/E553_asset_output_binding.json')['bindings']);assert sha(b['archive_path'])==b['archive_SHA256'];summary=load('results/E553/assets/summary.json');by_id={r['image_id']:r for r in summary['cases']};audits=[]
with tarfile.open(b['archive_path'],'r:gz') as archive:
    members=archive.getmembers()
    for case in b['cases']:
        r=by_id[case['image_id']]
        if r['status']=='SKIPPED_NO_TARGET':assert not case['coverage']['source_acquisition_requested'];audits.append(dict(image_id=case['image_id'],status='SKIPPED_NO_TARGET'));continue
        if r['status']!='ASSETS_READY_METADATA_ONLY':audits.append(dict(image_id=case['image_id'],status='REFUSAL_PRESERVED',producer_status=r['status']));continue
        receipt=r['TIFF_receipt'];target=case['selection']['member'];matches=[m for m in members if m.name==target['name']];assert len(matches)==1 and matches[0].isfile() and matches[0].size==target['size']==receipt['bytes'];digest=hashlib.sha256();count=0
        with archive.extractfile(matches[0]) as source,Path(receipt['raw_path']).open('rb') as local:
            while True:
                block=source.read(1048576)
                if not block:assert local.read(1)==b'';break
                assert local.read(len(block))==block;digest.update(block);count+=len(block)
        assert digest.hexdigest()==receipt['sha256'] and count==receipt['bytes'];primary=r['primary_receipt'];assert primary['URL']==case['primary_URL'] and primary['HTTP_status']==200 and sha(primary['raw_path'])==primary['sha256'] and Path(primary['raw_path']).stat().st_size==primary['bytes']<=33554432
        with Image.open(primary['raw_path']) as image:assert image.format=='JPEG' and list(image.size)==case['expected_dimensions'] and image.mode=='RGB' and image.getexif().get(274) in [None,1]
        with Path(receipt['raw_path']).open('rb') as file:
            prefix=file.read(8);order='<' if prefix[:2]==b'II' else '>' if prefix[:2]==b'MM' else None;assert order and struct.unpack_from(order+'H',prefix,2)[0]==42;offset=struct.unpack_from(order+'I',prefix,4)[0];assert offset<count;file.seek(offset);n=struct.unpack(order+'H',file.read(2))[0];assert n<=4096;tags={}
            for _ in range(n):
                entry=file.read(12);tag,kind,num=struct.unpack_from(order+'HHI',entry)
                if tag in [256,257,274]:assert kind in [3,4] and num==1;tags[tag]=struct.unpack_from(order+('H' if kind==3 else 'I'),entry,8)[0]
        assert [tags[256],tags[257]]==case['expected_dimensions'] and tags.get(274) in [None,1];audits.append(dict(image_id=case['image_id'],status='PASS_EXACT_SELECTED_SOURCE_AND_PRIMARY_METADATA',TIFF_bytes=count,TIFF_SHA256=digest.hexdigest(),classic_TIFF_base_dimension_orientation_scalars_checked=True,no_native_pixel_decode=True))
assert summary['P3_all_requested_assets_ready']==(all(r['status']=='ASSETS_READY_METADATA_ONLY' for r in summary['cases'] if r['status']!='SKIPPED_NO_TARGET') if summary['requested_images'] else 'NOT_EVALUATED');dump(Path('results/E553/assets/independent_source_asset_audit.json'),dict(status='pass_preserved_source_integrity_and_readiness',cases=audits,shared_tar_gzip_and_Pillow_JPEG_header_codec_disclosed=True,raw_classic_TIFF_scalar_parser_independent=True,no_native_pixel_or_protected_text_decode=True))

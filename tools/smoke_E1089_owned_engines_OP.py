"""Owned production-path smoke test, not full qualification or source admission."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
from tools.E1089_driver import run
assert io.verify(io.OWNED_MANIFEST);root=io.BASE+'/qualification/engine_smoke_v1';io.owned(root).mkdir(exist_ok=False);items=io.read('data/metadata/E1089_owned_inputs.json')['PDFs'];records=[]
for i,(name,mode)in enumerate([('E1088_two','FONT'),('E1088_blank_second','RASTER'),('E1088_two','RASTER')]):
    item=items[name];folder=root+'/'+str(i);io.owned(folder).mkdir();source=folder+'/owned.pdf';io.owned(source).open('xb').write(io.owned(item['path']).read_bytes());c=dict(source=source,source_bytes=item['bytes'],source_SHA256=item['SHA256'],owned_page_count=item['count'])
    if mode=='RASTER':c['output_root']=folder+'/rasters'
    config=folder+'/config.json';io.write(config,c);a=run(mode,config,folder+'/run',True);io.write(folder+'/audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['all_owned_children_ended'];records.append(dict(name=name,mode=mode,status=a['status'],primary=a['primary']))
io.write('data/metadata/E1089_owned_engine_smoke_v1.json',dict(utc=io.now(),status='PASS',records=records,not_full_qualification=True,source_document_APIs=0,new_view_image_calls=0));print('E1089 owned full production binding/runtime/font/paired-render smoke PASS; no source API or image tool call.')

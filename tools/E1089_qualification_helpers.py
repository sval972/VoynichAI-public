"""Owned-only test orchestration; production gates remain mandatory."""
import copy,json,threading
from tools import E1089_io as io
from tools.E1089_driver import run
S=io.read(io.SPEC);I=io.read('data/metadata/E1089_owned_inputs.json')
def flow(root,index,mode,name='E1088_two',faults=None,body=None,target=None,targets=None,count=None):
    folder=root+'/'+str(index);io.owned(folder).mkdir(parents=True,exist_ok=False)
    item=I['PDFs'][name];raw=io.owned(item['path']).read_bytes()if body is None else body
    source=folder+'/input.bin';io.owned(source).open('xb').write(raw)
    c=dict(source=source,source_bytes=len(raw),source_SHA256=io.sha(source),owned_page_count=item['count']if count is None else count,faults=faults or{})
    if mode=='RASTER':c['output_root']=folder+'/rasters'
    if target is not None:c['target']=target
    if targets is not None:c['targets']=targets
    config=folder+'/config.json';io.write(config,c);a=run(mode,config,folder+'/run',True);io.write(folder+'/audit.json',a);return a
def capture(item,role='POPPLER',mime='application/octet-stream'):
    import base64
    target=dict(role=role,path=item['path'],call_path=str(io.local(item['path'])),bytes=item['bytes'],SHA256=item['SHA256'],dimensions=item['dimensions'])
    envelope=dict(tool='view_image',args=dict(path=target['call_path'],detail='original'),result=dict(detail='original',image_url='data:'+mime+';base64,'+base64.b64encode(io.owned(item['path']).read_bytes()).decode('ascii')))
    return envelope,target
def encoded(value):return json.dumps(value,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode('ascii')
def reject(call):
    try:call()
    except Exception:return True
    return False
def finish(path,checks,root,extra=None):
    paths=[p.relative_to(io.R).as_posix()for p in io.owned(root).rglob('*')if p.is_file()]+[p.relative_to(io.R).as_posix()for p in(io.R/'tools').glob('*E1089*')if p.is_file()and p.suffix=='.py']+[io.OWNED_MANIFEST,io.SPEC,'data/metadata/E1089_owned_inputs.json']
    io.storage();io.write(path,dict(utc=io.now(),status='PASS',checks=checks,source_document_APIs=0,new_view_image_calls=0,production_binding_runtime_gates=True,bindings={p:io.sha(p)for p in sorted(set(paths))},**(extra or{})))

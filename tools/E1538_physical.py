"""Single frozen TRAIN image, finite exploratory views, immutable native pixels."""
from pathlib import Path
from hashlib import sha256
from math import ceil,floor
import io,json,ssl,subprocess,sys,time,urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.E1520 import base
from tools.E1519_cost import working_set
from PIL import Image,ImageDraw
OUT='results/E1538';REG='data/metadata/E1538_physical_registration.json';SCOPE='data/metadata/E1538_physical_scope.json';PROTOCOL='experiments/E1538_PHYSICAL_STAGE_SCOPE.md';RAW='data/raw/E1538/f36v_1006145_original.jpg';CLEAR='data/metadata/E1538_received_SHA_clearance.json'

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise ValueError('Redirect refused; exact source only')

def envelope(size):
    w,h=size;return [ceil(.05*w),ceil(.05*h),floor(.95*w),floor(.95*h)]

def contained(box,outer):
    assert type(box)is list and len(box)==4 and all(type(x)is int for x in box);l,t,r,b=box;L,T,R,B=outer;assert L<=l<r<=R and T<=t<b<=B,'BOX_OUTSIDE_REGISTERED_ENVELOPE'

def validate_scope(scope,manifest,split):
    s=scope['source'];selected=scope['selected'];assert selected['page']=='f36v' and selected['group']=='f36' and split['f36']['split']=='train' and 'f36v' in split['f36']['pages'];assert len(selected['targets'])==6 and [r['kind'] for r in selected['targets']]==['wrapped']*2+['plain']*2+['bench']*2
    cs=[c for c in manifest['canvases'] if c['canvas_id']==s['canvas_id']];assert len(cs)==1;c=cs[0];assert c['label']=={'none':['36v']} and c['images'][0]['id']==s['url'] and (c['width'],c['height'])==(s['width'],s['height'])==(2849,3769)
    assert s['url']=='https://collections.library.yale.edu/iiif/2/1006145/full/full/0/default.jpg' and scope['formal_status']=='PROTOCOL_ACCESS_DEVIATION' and scope['observation_status']=='EXPLORATORY_AFTER_ACCESS_DEVIATION'

def guard(freeze,require_head=False):
    reg=base.load(REG);scope=base.load(SCOPE);assert all(base.sha(p)==h for p,h in reg['bindings'].items());validate_scope(scope,base.load('data/metadata/yale_canvases.json'),base.load('data/metadata/folio_split.json'));assert len(freeze)==40
    for p in (REG,SCOPE,PROTOCOL,'tools/E1538_physical.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if require_head:assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    else:assert subprocess.run(['git','merge-base','--is-ancestor',freeze,'HEAD'],cwd=ROOT).returncode==0
    return scope

def acquire(freeze):
    scope=guard(freeze,True);s=scope['source'];base.write(OUT+'/physical_acquisition_started.json',dict(freeze_commit=freeze,source=s,GET_budget=1,formal_status=scope['formal_status']));start=time.monotonic();path=ROOT/RAW;path.parent.mkdir(parents=True,exist_ok=True)
    try:
        opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()));size=0;digest=sha256()
        with opener.open(s['url'],timeout=45) as response:
            base.write(OUT+'/f36v_response_headers.json',dict(status=response.status,url=response.geturl(),headers=dict(response.headers)));assert response.status==200 and response.geturl()==s['url'] and 'image/jpeg' in response.headers.get('Content-Type','').lower()
            with path.open('xb') as target:
                while True:
                    chunk=response.read(16384)
                    if not chunk:break
                    size+=len(chunk);assert size<=16*1024**2 and time.monotonic()-start<90;target.write(chunk);digest.update(chunk)
        assert size>1000
        with Image.open(path) as im:assert im.format=='JPEG' and im.size==(s['width'],s['height']) # Header only; no pixel decode.
        receipt=dict(status='ACQUIRED_HEADER_ONLY',freeze_commit=freeze,source=s,raw_path=RAW,bytes=size,sha256=digest.hexdigest(),JPEG_pixel_decodes=0,views=0,seconds=time.monotonic()-start,formal_status=scope['formal_status']);base.write(OUT+'/physical_acquisition_complete.json',receipt);print(json.dumps(receipt))
    except BaseException as e:base.write(OUT+'/physical_acquisition_original_failure.json',dict(error_type=type(e).__name__,error=str(e),attempted=s['url'],remaining_GET_and_views_retired=True,no_retry=True));raise

def committed_coordinates(path):
    assert path.startswith('data/metadata/E1538_') and path.endswith('.json');head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert sha256(subprocess.check_output(['git','show',f'{head}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path);return base.load(path),head

def derive(source,mode,coordinates,scope):
    outer=envelope(source.size);outputs=[]
    if mode=='overview':
        aid=source.crop(outer);size=(1600,round(aid.height*1600/aid.width));aid=aid.resize(size,Image.Resampling.LANCZOS);return [('f36v_central_overview.png',aid,dict(source_box=outer,transform='LANCZOS width1600',output_size=list(size)))]
    if mode=='strips':
        assert len(coordinates['lines'])==len(scope['selected']['lines'])==3
        for i,(r,selected) in enumerate(zip(coordinates['lines'],scope['selected']['lines'],strict=True)):
            assert r['line_rank']==i and r['locus']==selected['locus'];box=r['source_box']
            if box is None:continue
            contained(box,outer);crop=source.crop(box);outputs.append((f'f36v_line_{i}.png',crop,dict(line_rank=i,locus=r['locus'],source_box=box,transform='native1:1')))
        return outputs
    assert mode=='details' and len(coordinates['targets'])==6;lines=coordinates['line_coordinates']['lines'];tiles=[];meta=[]
    for i,(r,selected) in enumerate(zip(coordinates['targets'],scope['selected']['targets'],strict=True)):
        assert r['target_index']==i and r['locus']==selected['locus'];box=r['source_box'];m=dict(target_index=i,locus=r['locus'],line_rank=selected['line_rank'],source_box=box)
        if box is None:tiles.append(None);meta.append(m|dict(status='UNKNOWN_LOCATION'));continue
        contained(box,outer);linebox=lines[selected['line_rank']]['source_box'];assert linebox is not None;contained(box,linebox);crop=source.crop(box);assert crop.width<=500 and crop.height<=500;tiles.append(crop);meta.append(m|dict(status='NATIVE_PIXELS'))
    tw=max([im.width for im in tiles if im is not None]+[100]);th=max([im.height for im in tiles if im is not None]+[100]);panel=Image.new('RGB',(2*(tw+20),3*(th+40)),'white');draw=ImageDraw.Draw(panel)
    for i,im in enumerate(tiles):
        x=(i%2)*(tw+20)+10;y=(i//2)*(th+40)+30;draw.text((x,y-20),'T'+str(i)+(' UNKNOWN' if im is None else ''),fill='black')
        if im is not None:panel.paste(im,(x,y));assert panel.crop((x,y,x+im.width,y+im.height)).tobytes()==im.convert('RGB').tobytes()
        meta[i]['panel_pixel_origin']=[x,y]
    return [('f36v_six_target_panel.png',panel,dict(targets=meta,transform='native1:1; whitepadding/labelsoutsidepixels',tile_size=[tw,th]))]

def render(freeze,mode,coordinate_path=None):
    scope=guard(freeze);receipt=base.load(OUT+'/physical_acquisition_complete.json');assert receipt['freeze_commit']==freeze and receipt['raw_path']==RAW and receipt['sha256']==base.sha(RAW);clear=base.load(CLEAR);assert clear['source_sha256']==receipt['sha256'] and clear['pixels_admitted'] is True and clear['no_first_use_or_pristine_claim'] is True
    coordinate_commit=None;coordinates=None
    if mode!='overview':coordinates,coordinate_commit=committed_coordinates(coordinate_path)
    if mode=='strips':assert (ROOT/OUT/'overview_render_complete.json').exists()
    if mode=='details':
        strips=base.load(OUT+'/strips_render_complete.json');assert coordinates['line_coordinates_path']==strips['coordinates'] and coordinates['line_coordinates_sha256']==strips['coordinate_sha256']==base.sha(strips['coordinates']);coordinates=coordinates|dict(line_coordinates=base.load(strips['coordinates']))
    base.write(OUT+f'/{mode}_render_started.json',dict(freeze_commit=freeze,coordinates=coordinate_path,coordinate_commit=coordinate_commit,formal_status=scope['formal_status']));start=time.monotonic()
    try:
        with Image.open(ROOT/RAW) as source:
            assert source.format=='JPEG' and source.size==(2849,3769) and source.getexif().get(274,1)==1;source.load();assert source.mode=='RGB';items=derive(source,mode,coordinates,scope)
        outputs=[]
        for name,im,meta in items:
            path=OUT+'/'+name
            with (ROOT/path).open('xb') as stream:im.save(stream,format='PNG')
            outputs.append(dict(path=path,file_sha256=base.sha(path),decoded_pixel_sha256=sha256(im.tobytes()).hexdigest(),size=list(im.size),mode=im.mode,view_events_used=0,**meta))
        assert time.monotonic()-start<90 and working_set()<1024**3;result=dict(status='READY_NOT_VIEWED',render_mode=mode,source_sha256=receipt['sha256'],original_JPEG_decode_passes=1,outputs=outputs,coordinates=coordinate_path,coordinate_sha256=base.sha(coordinate_path) if coordinate_path else None,coordinate_commit=coordinate_commit,seconds=time.monotonic()-start,formal_status=scope['formal_status'],observation_status=scope['observation_status']);base.write(OUT+f'/{mode}_render_complete.json',result);print(json.dumps(result))
    except BaseException as e:base.write(OUT+f'/{mode}_render_original_failure.json',dict(error_type=type(e).__name__,error=str(e),remaining_view_and_render_scope_retired=True,no_retry=True));raise

def selfcheck():
    im=Image.new('RGB',(600,800),'white');draw=ImageDraw.Draw(im);draw.rectangle((100,100,300,300),fill='black');scope=dict(selected=dict(lines=[dict(locus='owned.'+str(i)) for i in range(3)],targets=[dict(locus='owned.'+str(i//2),line_rank=i//2) for i in range(6)]));lines=dict(lines=[dict(line_rank=i,locus='owned.'+str(i),source_box=[50,50+200*i,550,240+200*i]) for i in range(3)])
    assert envelope((600,800))==[30,40,570,760];overview=derive(im,'overview',None,scope);assert overview[0][1].width==1600
    strips=derive(im,'strips',lines,scope);assert len(strips)==3 and strips[0][1].tobytes()==im.crop(lines['lines'][0]['source_box']).tobytes()
    targets=[dict(target_index=i,locus='owned.'+str(i//2),source_box=[100+40*(i%2),100+200*(i//2),130+40*(i%2),180+200*(i//2)]) for i in range(6)];coords=dict(targets=targets,line_coordinates=lines);panel=derive(im,'details',coords,scope);assert len(panel)==1 and len(panel[0][2]['targets'])==6
    unknown=dict(coords,targets=[dict(r,source_box=None) for r in targets]);assert all(r['status']=='UNKNOWN_LOCATION' for r in derive(im,'details',unknown,scope)[0][2]['targets'])
    for box in [[0,0,10,10],[30,40,570,761],[40,50,40,60],[40.,50,60,70]]:
        try:contained(box,envelope(im.size))
        except AssertionError:pass
        else:raise AssertionError('bad box')
    scope_real=base.load(SCOPE);validate_scope(scope_real,base.load('data/metadata/yale_canvases.json'),base.load('data/metadata/folio_split.json'));bad=dict(base.load('data/metadata/folio_split.json'));bad['f36']=dict(split='validation',pages=['f36v'])
    try:validate_scope(scope_real,base.load('data/metadata/yale_canvases.json'),bad)
    except AssertionError:pass
    else:raise AssertionError('wrong role')
    return dict(actual_source_bytes_read=0,owned_bitmap_exact_native_crop=True,six_target_panel_pixels_exact=True,null_targets_retained=True,detail_boxes_restricted_to_original_strips=True,central_envelope_and_invalid_box_refusal=True,independent_scope_manifest_split_guard=True,ordinary_TRAIN_source_only=True,formal_access_deviation_not_hidden=True)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='qualify':checks=selfcheck();base.write(OUT+'/owned_physical_qualification.json',checks);print(json.dumps(checks))
    else:
        freeze=sys.argv[sys.argv.index('--freeze-commit')+1]
        if mode=='acquire':acquire(freeze)
        else:render(freeze,mode,sys.argv[sys.argv.index('--coordinates')+1] if '--coordinates' in sys.argv else None)

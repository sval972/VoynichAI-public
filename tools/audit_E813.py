"""Independent original-PNG extraction and scan-based measurement audit."""
from pathlib import Path
from datetime import datetime,timezone
import json,sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E813_reference import foreground,analyze
from PIL import Image
B='results/E813/v1';read=lambda p:json.loads((R/p).read_text());sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()

def independent_extract(path,rectangles,size):
    with Image.open(path) as im:
        if im.format!='PNG' or im.mode not in ('L','RGB'):raise ValueError('UNSUPPORTED_SOURCE_FORMAT_OR_MODE')
        if [im.width,im.height]!=size or im.width*im.height>6000000:raise ValueError('SOURCE_DIMENSION_GATE')
        count=0
        for b in rectangles:
            if not isinstance(b,list) or len(b)!=4 or any(type(z)!=int for z in b) or b[0]<0 or b[1]<0 or b[2]>im.width or b[3]>im.height or b[2]<=b[0] or b[3]<=b[1]:raise ValueError('REGION_BOUNDS_GATE')
            n=(b[2]-b[0])*(b[3]-b[1]);count+=n
            if n>20000 or count>120000:raise ValueError('REGION_PIXEL_CAP')
        im.load();rows=[]
        for box in rectangles:
            values=[]
            for y in range(box[1],box[3]):
                line=[]
                for x in range(box[0],box[2]):
                    p=im.getpixel((x,y));line.append([p[0],p[1],p[2]] if im.mode=='RGB' else p)
                values.append(line)
            rows.append({'whole':box,'mode':im.mode,'pixels':values})
        return {'PNG_mode':im.mode,'full_dimensions':[im.width,im.height],'full_PNG_decodes':1,'selected_regions':len(rows),'selected_pixels':count,'rasters':rows}

def main():
    bindings={}
    for label in ['preregistration','code_freeze']:
        p='data/metadata/E813_'+label+'.json';x=read(p);bindings[p]=sha(p)
        for p,h in x['bindings'].items():assert (R/p).resolve().is_relative_to(R) and sha(p)==h,p;bindings[p]=h
    for item in read('data/metadata/E813_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(item['path']).read_bytes()).hexdigest()==item['sha256']
    for tag in ['E813_qualification_v1','OP_E813_integration_v1','E813_freeze_v1','E813_run_v1']:
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    guard=read('logs/storage_resume_2026_10_03/E813_run_v1_guard.json');l=read(B+'/producer_launch.json');s=read(B+'/producer_supervisor.json');assert s['child_ended'] and s['returncode']==0 and not s['timeout'] and s['child_pid']==l['child_pid'] and s['parent_pid']==l['parent_pid']==guard['worker_pid'] and l['utc']<=s['utc']<=guard['finished_utc']
    for k in ['stdout','stderr']:assert sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
    reg=read('data/metadata/E813_preregistration.json');old=read('results/E812/v1/observations/13_observation.json');assert [f['slot'] for f in old['figures']]==[1,2,3,4,5,6] and sha(reg['source_image_path'])==reg['source_image_sha256'] and reg['thresholds']==[128,64,192]
    stop_path=R/B/'source/stop.json';error=None
    try:rasters=independent_extract(R/reg['source_image_path'],[f['whole'] for f in old['figures']],old['pixels'])
    except (ValueError,OSError) as e:error=str(e);rasters=None
    rows=[];gates={}
    if stop_path.exists():
        stop=read(B+'/source/stop.json');assert error==stop['reason'] and not (R/B/'source/measurements.json').exists() and not (R/B/'source/selected_rasters.json').exists();p1='NOT_READY';decodes=0;analyses=0
    else:
        assert error is None
        selected=read(B+'/source/selected_rasters.json');assert all(selected[k]==v for k,v in rasters.items())
        actual=read(B+'/source/measurements.json');assert len(actual['rows'])==18 and actual['full_PNG_decodes']==1 and actual['source_views']==0 and l['utc']<=selected['utc']<=actual['utc']<=s['utc']
        index=0
        for t in reg['thresholds']:
            subset=[]
            for f,raster in zip(old['figures'],rasters['rasters']):
                expected=analyze(foreground(raster,t),f['whole'],f['body_hint'],f['affix_hint']);a=actual['rows'][index];index+=1;assert a['source_slot']==f['slot'] and a['threshold']==t and a['output']==expected
                passed=expected['status']=='MEASURED' and expected['complete_ownership'] and expected['slot']==f['slot'];assert a['complete_pass']==passed;subset.append(passed)
                rows.append(dict(source_slot=f['slot'],threshold=t,status=expected['status'],reason=expected['reason'],calculated_slot=expected['slot'],ownership_gate=expected['complete_ownership'],complete_pass=passed,axis2=expected['axis2'],border_count=expected['border_count'],left_count=expected['left_count'],right_count=expected['right_count'],relative_centroid=expected['relative_centroid']))
            gates[str(t)]=all(subset)
        assert gates==actual['condition_gates'];p1='PRIMARY6OF6_PASS' if gates['128'] else 'PRIMARY_FAIL_OR_ABSTAIN';decodes=2;analyses=36
    assert sum(p.stat().st_size for p in (R/B/'source').rglob('*') if p.is_file())<=8388608
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    x=dict(utc=datetime.now(timezone.utc).isoformat(),P0='PASS_SCOPED_PROVENANCE',P1=p1,P2_sensitivity_gates={k:v for k,v in gates.items() if k!='128'},P3='NATIVE_TRANSFER_AND_FULL_ENCODER_NOT_READY',condition_gates=gates,rows=rows,total_full_PNG_decodes=decodes,total_selected_condition_computations=analyses,new_visual_views=0,new_distinct_pages=0,independent_original_pixel_extraction=True,manual_hints_and_known_labels_not_blind=True,no_native_or_holdout_exposure=True,bindings=bindings,checked_bindings=len(bindings))
    with (R/B/'independent_audit.json').open('x') as f:json.dump(x,f,indent=2);f.write('\n')
    print(json.dumps({k:x[k] for k in ['P0','P1','P2_sensitivity_gates','checked_bindings']}))

if __name__=='__main__':main()

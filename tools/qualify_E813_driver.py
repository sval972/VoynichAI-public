from pathlib import Path
import sys,json,hashlib,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E813_io as io,E813_model as p,E813_reference as q
from tools.E813_fixtures import fixtures,arch
from tools.E813_pixels import extract,bounded_json
from PIL import Image
O=io.BASE+'/qualification';checks=[];digest=hashlib.sha256()
for bits in range(4096):
    f={(i%4,i//4) for i in range(12) if bits>>i&1}
    for k in range(7):
        a=p.paired(f,[0,0,4,3],k);b=q.paired(f,[0,0,4,3],k);c=p.residual(f,k);d=q.residual(f,k);assert a==b and c==d
        assert all((k-x,y) in a and 2*x!=k for x,y in a)
        assert {(k-(k-x),y) for x,y in f}==f
        digest.update(json.dumps([bits,k,sorted(a),sorted(c)],separators=(',',':')).encode())
checks.append('all4096binary4x3masks_at7axes_paired_residual_closure')
for t in [128,64,192]:
    for value in range(256):
        r=dict(whole=[0,0,1,1],mode='L',pixels=[[value]]);assert p.foreground(r,t)==q.foreground(r,t)==({(0,0)} if value<t else set())
    for value in [[0,0,0],[255,255,255],[t-1,t,t+1],[t-2,t,t+1],[t,t,t],[t-1,t-1,t-1]]:
        r=dict(whole=[0,0,1,1],mode='RGB',pixels=[[value]]);assert p.foreground(r,t)==q.foreground(r,t)==({(0,0)} if sum(value)<3*t else set())
checks.append('all_Lvalues_and_RGB_boundary_triplets_at3thresholds')
for r,t in [(dict(whole=[0,0,1,1],mode='L',pixels=[[True]]),128),(dict(whole=[0,0,1,1],mode='RGB',pixels=[[[0,False,0]]]),128),(dict(whole=[0,0,1,1],mode='P',pixels=[[0]]),128),(dict(whole=[0,0,1,1],mode='L',pixels=[[0]]),True)]:
    for m in [p,q]:
        try:m.foreground(r,t)
        except ValueError:pass
        else:raise AssertionError('invalid raster')
checks.append('invalid_raster_types_modes_threshold')
fs=fixtures();results=[]
for f in fs:
    points={tuple(x) for x in f['foreground']};a=p.analyze(points,f['whole'],f['body_hint'],f['affix_hint']);b=q.analyze(points,f['whole'],f['body_hint'],f['affix_hint']);assert a==b
    assert a['status']=='MEASURED' and a['complete_ownership'] and a['slot']==f['slot'],(f['slot'],a['reason'],a['slot'],a['axis2'])
    # Binary masks are identical at all three fixed cutoffs, explicitly exercised.
    rows=[[0 if (x,y) in points else 255 for x in range(96)] for y in range(96)];raster=dict(whole=f['whole'],mode='L',pixels=rows)
    for t in [128,64,192]:
        fp=p.foreground(raster,t);fq=q.foreground(raster,t);assert fp==fq==points
        assert p.analyze(fp,f['whole'],f['body_hint'],f['affix_hint'])==q.analyze(fq,f['whole'],f['body_hint'],f['affix_hint'])==a
    other=p.analyze(points,f['whole'],f['body_hint'],[1,1,2,2]);assert all(other[k]==a[k] for k in ['axis2','axis_scores','matched','residual','slot','dominant_side','level','relative_centroid']);checks.append('affixhint_not_feature_'+str(f['slot']))
    results.append(dict(slot=f['slot'],output=a))
checks.append('six_synthetic_positions_all3cutoffs_complete')
negative=[]
for condition in ['shift_body12','large_left_neighbor']:
    rows=[]
    for f in fs:
        points={tuple(x) for x in f['foreground']};body=list(f['body_hint'])
        if condition=='shift_body12':body[0]+=12;body[2]+=12
        else:points|={(x,y) for x in range(4,21) for y in range(36,66)}
        a=p.analyze(points,f['whole'],body,f['affix_hint']);b=q.analyze(points,f['whole'],body,f['affix_hint']);assert a==b
        rows.append(dict(slot=f['slot'],complete_pass=a['status']=='MEASURED' and a['complete_ownership'] and a['slot']==f['slot'],output=a))
    assert not all(r['complete_pass'] for r in rows);negative.append(dict(condition=condition,complete_six_gate=False,individual_passes=sum(r['complete_pass'] for r in rows),rows=rows));checks.append('negative_'+condition)
for name,points in [('blank',set()),('pure_arch',arch()),('single_line',{(48,y) for y in range(20,64)})]:
    a=p.analyze(points,[0,0,96,96],[29,16,68,68],[20,20,30,30]);assert a==q.analyze(points,[0,0,96,96],[29,16,68,68],[20,20,30,30]) and a['status']=='ABSTAIN';checks.append('abstain_'+name)
for y,level in [(29,'upper'),(30,'middle'),(40,'middle'),(41,'lower')]:
    f={(x,z) for x in [30,60] for z in range(20,51)}|{(x,y) for x in range(15,19)};a=p.analyze(f,[0,0,96,96],[26,16,65,55],[14,y,20,y+1]);assert a==q.analyze(f,[0,0,96,96],[26,16,65,55],[14,y,20,y+1]) and a['status']=='MEASURED' and a['level']==level;checks.append('centroid_boundary_'+str(y))
f={(x,y) for x in [10,12,14] for y in range(10,26)};a=p.analyze(f,[0,0,40,40],[7,7,19,29],[1,1,3,3]);assert a==q.analyze(f,[0,0,40,40],[7,7,19,29],[1,1,3,3]) and a['axis2']==24;checks.append('axis_tie_closest_then_lowest')
f=arch()|{(0,0)};a=p.analyze(f,[0,0,96,96],[29,16,68,68],[20,20,30,30]);assert a==q.analyze(f,[0,0,96,96],[29,16,68,68],[20,20,30,30]) and a['reason']=='INCOMPLETE_SUPPORT';checks.append('border_support_refusal')
for whole,body,affix,points in [([0,0,96,96],[True,16,68,68],[20,20,30,30],set()),([0,0,96,96],[29,16,100,68],[20,20,30,30],set()),([0,0,96,96],[29,16,68,68],[20,20,30,30],{(True,30)}),([0,0,96,96],[29,16,30,68],[20,20,30,30],set())]:
    for m in [p,q]:
        try:m.analyze(points,whole,body,affix)
        except ValueError:pass
        else:raise AssertionError('geometry schema')
checks.append('bounds_bool_and_degenerate_inputs_rejected')
# Actual PNG codec/extraction on self-created samples, not source images.
rectangles=[[0,0,8,8],[8,0,16,8],[16,0,24,8],[0,8,8,16],[8,8,16,16],[16,8,24,16]]
for mode in ['L','RGB']:
    im=Image.new(mode,(32,24));access=im.load()
    for y in range(24):
        for x in range(32):access[x,y]=(x*7+y*3)%256 if mode=='L' else ((x*7)%256,(y*13)%256,(x*3+y*11)%256)
    path=io.local(O+'/synthetic_'+mode+'.png');im.save(path);got=extract(path,rectangles,[32,24]);assert got['full_PNG_decodes']==1 and got['selected_pixels']==384
    for b,r in zip(rectangles,got['rasters']):assert r['pixels']==[[list(im.getpixel((x,y))) if mode=='RGB' else im.getpixel((x,y)) for x in range(b[0],b[2])] for y in range(b[1],b[3])]
    checks.append('actual_synthetic_PNG_extraction_'+mode)
for mode in ['RGBA','P','1']:
    path=io.local(O+'/unsupported_'+mode+'.png');Image.new(mode,(32,24)).save(path)
    try:extract(path,rectangles,[32,24])
    except ValueError:checks.append('refuse_mode_'+mode)
    else:raise AssertionError('mode rescue')
folder=io.local(O+'/budget');folder.mkdir();bounded_json(folder/'first.json',{'x':1},folder,64)
try:bounded_json(folder/'excess.json',{'x':'a'*100},folder,64)
except ValueError:assert not (folder/'excess.json').exists();checks.append('artifact_cap_before_write')
else:raise AssertionError('cap')
children=[]
for name,command,timeout,code,timed in [('success',[io.BUNDLED,'-c','print("ok")'],10,0,False),('failure',[io.BUNDLED,'-c','raise SystemExit(7)'],10,7,False),('timeout',[io.BUNDLED,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code);children.append(name)
io.write(O+'/fixtures.json',dict(synthetic=fs,positive=results,negative=negative))
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',checks=checks,check_count=len(checks),primitive_masks=4096,primitive_axes=7,primitive_comparisons=28672,primitive_result_sha256=digest.hexdigest(),owned_process_cases=children,no_source_body_or_views=True,synthetic_source_images=True))
print(json.dumps(dict(status='PASS',checks=len(checks),primitive_comparisons=28672,owned_process_cases=len(children))))

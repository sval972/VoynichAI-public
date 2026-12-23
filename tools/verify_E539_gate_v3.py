from pathlib import Path
from collections import Counter
import sys,struct,base64,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E539_audit_v3_binding.json')['bindings']);p=load('data/metadata/E539_preregistration_v2.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E539_output_binding_v2.json')['bindings']);o=Path('results/E539/v2');rows=load(o/'complete_synthetic_tiff_cases.json');assert len(rows)==1296;counts=Counter()
for row in rows:
    raw=base64.b64decode(row['raw_TIFF_base64'],validate=True);assert hashlib.sha256(raw).hexdigest()==row['sha256'];order='<' if raw[:2]==b'II' else '>' if raw[:2]==b'MM' else None;assert order is not None
    assert struct.unpack_from(order+'H',raw,2)[0]==42;offset=struct.unpack_from(order+'I',raw,4)[0];n=struct.unpack_from(order+'H',raw,offset)[0];tags={}
    for i in range(n):
        pos=offset+2+12*i;tag,kind,num=struct.unpack_from(order+'HHI',raw,pos);assert tag not in tags
        if tag not in [256,257,258,262,274,277]:continue
        assert kind in [3,4] and 0<num<=16;size=2 if kind==3 else 4;where=pos+8 if size*num<=4 else struct.unpack_from(order+'I',raw,pos+8)[0];assert where+size*num<=len(raw);tags[tag]=struct.unpack_from(order+('H' if kind==3 else 'I')*num,raw,where)
    assert struct.unpack_from(order+'I',raw,offset+2+12*n)[0]==0
    assert tags[256]==(row['width'],) and tags[257]==(row['height'],);orientation=tags.get(274,(None,))[0];assert orientation==row['orientation'];r=row['result'];assert r['orientation_tag']==orientation and r['width']==row['width'] and r['height']==row['height'] and r['bits_per_sample']==list(tags.get(258,())) and r['photometric_tag']==tags[262][0] and not r['pixels_loaded']
    reported=(row['height'],row['width']) if orientation in [5,6,7,8] else (row['width'],row['height']);assert (r['reported_width'],r['reported_height'])==reported
    wanted='REFUSED_ORIENTATION_TRANSFORM' if orientation not in [None,1] else 'REFUSED_UNQUALIFIED_MODE' if row['mode']=='1' else 'METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED';assert r['status']==wanted;counts[wanted]+=1
assert dict(counts)==p['predicted_status_counts']
routes=load(o/'route_cases.json');expected={prefix+'jp2/admin-upload/f/example.tif' for prefix in ['', 'images/','digipal_project/','digipal_project/images/','./','./images/','./digipal_project/','./digipal_project/images/']}
for row in routes:assert (row['result']['status']=='EXACT_DECLARED_ROUTE_CANDIDATE')==(row['headers'][0]['name'] in expected)
dump(o/'independent_scalar_ifd_audit_v3.json',dict(status='pass',synthetic_IFDs=1296,status_counts=dict(counts),route_cases=len(routes),no_Pillow_or_production_gate_import=True,restricted_generated_classic_TIFF_only=True,native_pixels_or_archive_headers=False))

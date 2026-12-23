"""Explicitly preserve unqualified v1 code; strengthen links before any source use."""
from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
io.guard('OP_E1089_engine_qualification_v1');assert not io.local(io.FREEZE).exists()
archive=io.BASE+'/qualification/prequalification_code_v1';io.owned(archive).mkdir(exist_ok=False);records={}
for name in ['tools/E1089_io.py','tools/E1089_pair_links.py','tools/E1089_lifecycle.py']:
    raw=io.local(name).read_bytes();dest=archive+'/'+Path(name).name;io.owned(dest).open('xb').write(raw);records[name]=dict(copy=dest,SHA256=io.sha(dest))
changes=[]
def change(name,old,new):
    p=io.local(name);text=p.read_text();assert text.count(old)==1;before=io.sha(name);p.write_text(text.replace(old,new),encoding='utf8',newline='\n');changes.append(dict(path=name,before_SHA256=before,after_SHA256=io.sha(name)))
change('tools/E1089_io.py',"OWNED_MANIFEST='data/metadata/E1089_owned_qualification_manifest.json'","OWNED_MANIFEST='data/metadata/E1089_owned_qualification_manifest_v2.json'")
change('tools/E1089_pair_links.py',"    assert raster['primary']is True", "    assert type(raster['projection'])is list and len(raster['projection'])==2 and [v['renderer']for v in raster['projection']]==s['roles']\n    assert all(type(a[k])is bool for a in [raster,observation_audit]+list(deliveries.values())for k in ['source_identity_after','all_owned_children_ended'])\n    assert raster['primary']is True")
change('tools/E1089_lifecycle.py',"'data/metadata/E1089_engine_qualification.json'","'data/metadata/E1089_engine_qualification_v2.json'")
change('tools/E1089_lifecycle.py',"'OP_E1089_engine_qualification_v1'","'OP_E1089_engine_qualification_v2'")
# The original owned edition and all its outputs remain unchanged.
for old,new,replacements in [
('tools/qualify_E1089_font_objects_OP.py','tools/qualify_E1089_font_objects_v2_OP.py',[('font_object_checks.json','font_object_checks_v2.json')]),
('tools/qualify_E1089_engines_OP.py','tools/qualify_E1089_engines_v2_OP.py',[('engine_controls_v1','engine_controls_v2'),('qualify_E1089_font_objects_OP.py','qualify_E1089_font_objects_v2_OP.py'),('font_object_checks.json','font_object_checks_v2.json'),('E1089_engine_qualification.json','E1089_engine_qualification_v2.json')]),
('tools/smoke_E1089_owned_engines_OP.py','tools/smoke_E1089_owned_engines_v2_OP.py',[('engine_smoke_v1','engine_smoke_v2')])]:
    text=io.local(old).read_text()
    for a,b in replacements:text=text.replace(a,b)
    io.local(new).open('x',encoding='utf8',newline='\n').write(text)
io.write('data/metadata/E1089_prequalification_v2_change.json',dict(utc=io.now(),archived_originals=records,changes=changes,reason='Require exactly two ordered raster records and true boolean provenance fields in combined-path checker; add missing/truncated/extra raster controls before source. Manifest v1 and owned engine edition remain untouched; v2 will requalify all actual production paths.',source_document_APIs=0,source_image_calls=0))
print('E1089 explicit unqualified v1 snapshots retained; strengthened v2 linked-pair contract awaits fresh manifest and full requalification. No source use.')

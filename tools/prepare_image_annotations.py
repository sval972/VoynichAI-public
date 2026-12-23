from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.annotation import validate_annotation
O=Path('results/E135/v1');r=load('data/metadata/E135_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
cs=load('results/E134/v1/crop_manifest.json');lp='results/E123/v1/page_line_ledger.json';ledger=load(lp)
regions={
'f15v_1':[('lower','neighbor-line-contamination',[780,700,1930,720],'Lower-edge stroke fragments; may overlap target tails'),('split','uncertain-boundary-vicinity',[1790,630,1905,720],'Broad vicinity of opchor.dy versus opchordy; not an exact verified gap'),('clip','clipping-uncertainty',[1900,570,1930,720],'Right edge close to terminal tail; complete glyph not certified')],
'f16r_1':[('lower','neighbor-line-contamination',[350,535,2380,570],'Second-line tall strokes enter lower edge; target baseline also nearby'),('drawing','drawing-interruption',[1730,400,2080,570],'Central drawing vicinity overlaps text; not a safe exclusion mask'),('split','uncertain-boundary-vicinity',[1260,485,1430,570],'Broad opchy/dor vicinity; ZL uncertain versus IT certain space'),('clip','clipping-uncertainty',[350,550,2380,570],'Lower edge intersects competing stroke ownership')],
'f16r_10':[('upper','neighbor-line-contamination',[350,1140,1600,1180],'Preceding-line ink near top; overlapping target tall strokes possible'),('lower','neighbor-line-contamination',[350,1250,1600,1280],'Following-line strokes and target tails share bottom vicinity'),('drawing','drawing-interruption',[1530,1140,1600,1280],'Plant fragment at right; broad candidate region'),('split1','uncertain-boundary-vicinity',[680,1200,850,1280],'Broad dal[y:o],dal versus dalydal vicinity; neither exact gap nor glyph boundary certified'),('split2','uncertain-boundary-vicinity',[1050,1200,1190,1280],'Broad opchy/fchol vicinity; preserve ZL uncertain boundary'),('clip','clipping-uncertainty',[350,1260,1600,1280],'Lower stroke completeness unverified')]
}
docs=[]
for c in cs:
 witnesses=[dict(source_id=w['source_id'],ledger_path=lp,ledger_sha256=sha(lp),record_index=i,raw_source_lines=w['raw_source_lines'],source_sha256=w['source_sha256']) for i,w in enumerate(ledger) if w['locus_id']==c['locus_id']]
 rs=[dict(id='line',role='target-line-vicinity',box=c['box'],status='candidate',note='Existing E134 rectangle; includes competing ink and is not a clean label')]+[dict(id=i,role=role,box=b,status='candidate',note=n) for i,role,b,n in regions[c['id']]]
 a=dict(schema_version='voynich-candidate-geometry-1',source=dict(path=c['source'],sha256=c['source_sha256'],dimensions=c['source_dimensions'],folio_group=c['locus_id'].split('v.')[0].split('r.')[0],split='train'),crop=dict(id=c['id'],locus_id=c['locus_id'],box=c['box']),witnesses=witnesses,regions=rs,attribution='primed-assistant',certified_image_labels=False,masking_allowed=False)
 assert validate_annotation(a);docs.append(a)
p=O/'annotations.json';assert not p.exists();dump(p,docs);dump(O/'annotation_lock.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),path=p.as_posix(),sha256=sha(p),schema_sha256=sha('src/imaging/annotation.py'),records=len(docs),regions=sum(len(a['regions']) for a in docs),geometry='broad provisional vicinity, not exact stroke ownership',no_OCR_targets=True));print(dict(records=3,regions=sum(len(a['regions']) for a in docs)))
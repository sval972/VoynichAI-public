"""Independent source crosswalk and exact-pixel verification for E034."""
import re,sys,time
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
start=time.perf_counter();prior=prior_checks();reg=load('data/metadata/E034_preregistration.json');freeze=load('data/metadata/E034_mapping_freeze.json');m=load(freeze['path']);a=load('results/E034/v1/acquisition.json');pan=load('results/E034/v1/panel_localization.json');rr=load('results/E034/v1/regions.json');rev=load('results/E034/v1/visual_review.json');split=load('data/metadata/folio_split.json');cs=load('data/metadata/yale_canvases.json')['canvases'];old={c['slot']:c for c in load('results/E033/v1/selection.json')['cases']};cache={}
assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha(freeze['path'])==freeze['sha256']==a['mapping_sha256'];assert reg['frozen_utc']<m['created_utc']<=freeze['frozen_utc']<a['created_utc']<pan['created_utc'];assert sha('tools/fetch_foldout_cases.py')==a['script_sha256']
for p,h in m['hashes'].items():assert sha(p)==h,p
for source in load('data/metadata/E034_document_sources.json'):assert sha(source['path'])==source['sha256'];cache[source['path']]=source['sha256']
expected={'D3':('1006228',['f85r1'],[500,150,2600,3600]),'P2':('1006230',['f86v5','f86v3'],[0,0,4897,3788]),'D4':('1006251',['f101v1','f102r1','f102r2'],[0,0,8176,3864])}
images={};bytecount=0
for row in m['mappings']:
 slot=row['slot'];oid,surfaces,envelope=expected[slot];assert row['case_event_id']==old[slot]['event_id'];assert row['prior_case']==old[slot];assert row['viewing_envelope']==envelope
 text=(ROOT/row['source_document']).read_text(encoding='utf-8');assert sha(row['source_document'])==row['source_sha256'];start_at=text.index('ID="'+row['page']+'"');match=re.search('child_oid=(\d+)',text[start_at:]);assert match[1]==oid;assert row['source_anchor']==text[start_at:start_at+match.end()+240]
 if slot=='P2':assert 'showing pages 86v5 and 86v3 from left to right' in text[start_at:start_at+2000]
 if slot=='D4':assert 'showing pages 101v1, 102r1 and 102r2 from left to right' in text[start_at:start_at+2000]
 assert row['canvas']==next(c for c in cs if c['canvas_id'].endswith('/'+oid));assert list(row['documented_surfaces'])==surfaces
 for surface in surfaces:
  page='f101v' if surface=='f101v1' else surface;gs=[g for g,z in split.items() if page in z['pages']];assert len(gs)==1 and split[gs[0]]['split']=='train';assert row['documented_surfaces'][surface]==dict(canonical_page=page,folio_group=gs[0],split='train')
 e=next(e for e in a['images'] if e['slot']==slot);assert e['status']=='acquired';assert e['url']==row['canvas']['images'][0]['id'];assert e['overview_source_box']==envelope;assert len(e['attempts'])<=2
 for p,h in [(e['path'],e['sha256']),(e['overview'],e['overview_sha256'])]:assert sha(p)==h;cache[p]=h
 assert (ROOT/e['path']).stat().st_size==e['bytes']<=30_000_000;bytecount+=e['bytes']
 with Image.open(ROOT/e['path']) as im:
  assert list(im.size)==e['dimensions']==[row['canvas']['width'],row['canvas']['height']];images[slot]=im.copy()
  # Independently reproduce the masked overview bytes using the recorded recipe.
  import io
  buf=io.BytesIO();im.crop(envelope).resize(tuple(e['overview_size']),Image.Resampling.LANCZOS).save(buf,format='JPEG',quality=55);assert buf.getvalue()==(ROOT/e['overview']).read_bytes()
for region in rr:
 slot=region['slot'];box=region['box'];outer=expected[slot][2];assert outer[0]<=box[0]<box[2]<=outer[2] and outer[1]<=box[1]<box[3]<=outer[3];assert region['created_utc']>=pan['created_utc'];assert sha(region['source'])==region['source_sha256'];assert sha(region['path'])==region['sha256'];cache[region['path']]=region['sha256']
 with Image.open(ROOT/region['path']) as im:assert im.tobytes()==images[slot].crop(box).tobytes()
for slot in expected:assert sum(r['slot']==slot for r in rr)<=4
for row in pan['panels']:
 box=row['box'];outer=expected[row['slot']][2];assert outer[0]<=box[0]<box[2]<=outer[2] and outer[1]<=box[1]<box[3]<=outer[3]
cv=load('results/E034/v1/context_view.json');assert sha(cv['source'])==cv['source_sha256'];assert sha(cv['path'])==cv['sha256'];cache[cv['path']]=cv['sha256']
for p,h in rev['hashes'].items():assert sha(p)==h
for item in rev['items']:
 assert item['case_event_id']==old[item['slot']]['event_id'];assert item['regions']==[r['name'] for r in rr if r['slot']==item['slot']];assert not item['corpus_change'] and not item['independent_glyph_adjudication']
 for source,r in item['raw_source_rows'].items():
  assert r['source_id']==source and r['split']=='train' and r['locus_id']==item['locus_id'];assert split[r['folio_group']]['split']=='train'
assert '<!raised>' in next(i for i in rev['items'] if i['slot']=='D3')['raw_source_rows']['ZL']['raw_text']
assert rev['localized_cases']==sum(i['candidate_localized'] for i in rev['items'])==3
assert bytecount<=90_000_000
p=ROOT/'results/E034/v1/validation.json';result=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),documented_crosswalks=3,images=3,original_bytes=bytecount,exact_pixel_crops=len(rr),masked_overview_replays=3,visual_judgments_independently_verified=False,cache_hashes=cache,seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_foldout_mapping.py'))
if not p.exists():dump(p,result)
print({k:v for k,v in result.items() if k!='cache_hashes'})

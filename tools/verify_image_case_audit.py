"""Independent E033 selection/provenance/pixel audit, not glyph adjudication."""
import hashlib,math,sys,time
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks

def main():
 start=time.perf_counter();prior=prior_checks();out=ROOT/'results/E033/v1';s=load(out/'selection.json');reg=load('data/metadata/E033_preregistration.json');freeze=load('data/metadata/E033_case_freeze.json')
 assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha(freeze['selection'])==freeze['sha256']
 assert reg['frozen_utc']<s['created_utc']<=freeze['frozen_utc']
 for p,h in s['hashes'].items():assert sha(p)==h,p
 assert sha(out/'frame.jsonl.gz')==s['frame_sha256']
 frame=readgz(out/'frame.jsonl.gz');original=[]
 for fold in range(5):original.extend(e for e in readgz(f'results/E032/v1/scores_0_{fold}.jsonl.gz') if e['panel']=='ALL_EVA' and e['affected'])
 original={e['id']:e for e in original};raw={(e['view'],e['locus_id']):e for e in readgz('results/E030/v1/records.jsonl.gz')};split=load('data/metadata/folio_split.json')
 def h(x):return hashlib.sha256(('E033-v1|'+x).encode()).hexdigest()
 assert len(frame)==len(original)==782;assert len({e['id'] for e in frame})==782
 for e in frame:
  old=original[e['id']]
  for k,v in old.items():assert e[k]==v,(e['id'],k)
  z=raw['ZL|strict-v1',e['locus_id']];it=raw['IT|strict-v1',e['locus_id']]
  assert e['source_loci']=={'ZL':z,'IT':it};assert e['page']==z['page'];assert z['tokens'][e['token_index']]==e['token'];assert split[e['folio_group']]['split']=='train'
  assert e['witness_agreement']==(z['tokens']==it['tokens']);assert e['gain']==e['losses']['BASE']-e['losses']['LINE']
  expect=dict(disagreement=h('disagreement|'+e['id']),pair_event=h('pair-event|'+e['id']),pair_base=h('pair|'+e['base']),control=h('control|'+e['line_role']+'_'+e['ending']+'|'+e['id']))
  assert expect==e['ranks']
 def best(events,key):return sorted(events,key=key)[0]['id'] if events else None
 ids=[best([e for e in frame if e['folio_group']=='f24'],lambda e:(e['gain'],e['id'])),best([e for e in frame if e['folio_group']!='f24'],lambda e:(e['gain'],e['id'])),best(frame,lambda e:(-e['gain'],e['id'])),best([e for e in frame if not e['witness_agreement']],lambda e:(h('disagreement|'+e['id']),e['id']))]
 possible={}
 for e in frame:
  if e['witness_agreement'] and e['standalone_compatible']:possible.setdefault(e['base'],set()).add((e['line_role'],e['ending']))
 bases=[b for b,cells in possible.items() if {('interior','r'),('last','m')}<=cells];chosen=sorted(bases,key=lambda b:(h('pair|'+b),b))[0]
 for role,end in [('interior','r'),('last','m')]:ids.append(best([e for e in frame if e['base']==chosen and e['witness_agreement'] and e['standalone_compatible'] and (e['line_role'],e['ending'])==(role,end)],lambda e:(h('pair-event|'+e['id']),e['id'])))
 for role,end in [('interior','r'),('interior','m'),('last','r'),('last','m')]:ids.append(best([e for e in frame if (e['line_role'],e['ending'])==(role,end)],lambda e:(h('control|'+role+'_'+end+'|'+e['id']),e['id'])))
 assert ids==[c['event_id'] for c in s['cases']];assert [c['slot'] for c in s['cases']]==['D1','D2','D3','D4','P1','P2','C1','C2','C3','C4']
 canvases=load('data/metadata/yale_canvases.json')['canvases'];lookup={e['id']:e for e in frame}
 for c in s['cases']:
  assert c['event']==lookup[c['event_id']];page=c['event']['page'];cc=[x for x in canvases if x['label']=={'none':[page[1:]]}]
  assert c['canvas']==(cc[0] if len(cc)==1 else None);assert c['mapping_status']==('exact_single_canvas' if len(cc)==1 else 'unresolved_nonexact_canvas')
 a=load(out/'acquisition.json');assert freeze['frozen_utc']<a['created_utc'];assert a['case_freeze_sha256']==sha('data/metadata/E033_case_freeze.json');assert a['selection_sha256']==sha(freeze['selection']);assert a['script_sha256']==sha('tools/fetch_image_cases.py')
 expected_pages={c['event']['page'] for c in s['cases'] if c['canvas']};assert {x['page'] for x in a['images']}==expected_pages
 original_pixels={};cache_hashes={};total=0
 for e in a['images']:
  assert [g['split'] for g in split.values() if e['page'] in g['pages']]==['train'];assert len(e['attempts'])<=2
  assert e['status']=='acquired';assert sha(e['path'])==e['sha256'];assert (ROOT/e['path']).stat().st_size==e['bytes']<=30_000_000;total+=e['bytes'];cache_hashes[e['path']]=e['sha256']
  cv=next(c['canvas'] for c in s['cases'] if c['event']['page']==e['page']);assert e['url']==cv['images'][0]['id'];assert e['dimensions']==[cv['width'],cv['height']]
  with Image.open(ROOT/e['path']) as im:assert list(im.size)==e['dimensions'];original_pixels[e['page']]=im.copy()
  assert sha(e['preview_path'])==e['preview_sha256'];cache_hashes[e['preview_path']]=e['preview_sha256']
  with Image.open(ROOT/e['preview_path']) as im:assert list(im.size)==e['preview_size']
 assert len(a['images'])<=10 and total<=300_000_000
 for e in load(out/'display_overviews.json'):
  assert sha(e['source'])==e['source_sha256'];assert sha(e['path'])==e['sha256'];cache_hashes[e['path']]=e['sha256']
  with Image.open(ROOT/e['path']) as im:assert list(im.size)==e['dimensions']
 regions=load(out/'regions.json');assert len({r['name'] for r in regions})==len(regions);counts=Counter()
 for r in regions:
  assert sha(r['source'])==r['source_sha256'];assert sha(r['path'])==r['sha256'];cache_hashes[r['path']]=r['sha256'];counts[r['name'].split('_')[0]]+=1
  im=original_pixels[r['page']];x0,y0,x1,y1=r['box_xyxy_original_pixels'];assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
  with Image.open(ROOT/r['path']) as crop:assert crop.mode==im.mode and crop.size==(x1-x0,y1-y0) and crop.tobytes()==im.crop((x0,y0,x1,y1)).tobytes()
 assert all(n<=3 for n in counts.values())
 review=load(out/'visual_review.json');assert review['selection_sha256']==sha(out/'selection.json');assert review['acquisition_sha256']==sha(out/'acquisition.json');assert review['regions_sha256']==sha(out/'regions.json')
 for c,v in zip(s['cases'],review['items']):
  assert c['slot']==v['slot'] and c['event_id']==v['event_id'];assert v['regions']==[r['name'] for r in regions if r['name'].startswith(v['slot']+'_')]
  assert not v['corpus_change'] and not v['independent_glyph_adjudication']
  for r in regions:
   if r['name'] in v['regions']:assert r['page']==v['page']
  if c['canvas'] is None:assert not v['regions'] and not v['candidate_localized']
 good=[i for i in review['items'] if i['candidate_localized']]
 gates=dict(at_least_six_slots=len(good)>=6,f24_D1_localized=review['items'][0]['candidate_localized'],both_endings={x['ending'] for x in good}=={'r','m'},both_positions={x['line_role'] for x in good}=={'interior','last'})
 assert gates==review['operational_gates'];assert all(gates.values())==review['coverage_gate_pass'];assert review['reviewed_unique_occurrences']==len({x['event_id'] for x in good})
 result=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),frame_events=len(frame),slots=10,unique_selected_events=len(set(ids)),images=len(a['images']),original_image_bytes=total,exact_pixel_crops=len(regions),cache_hashes=cache_hashes,independent_selection_verified=True,visual_judgments_independently_verified=False,visual_limit='Only selection/provenance/pixels/record consistency are independently checked, not paleographic judgments.',main_holdout_computation=False,seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_image_case_audit.py'))
 p=out/'validation.json'
 if p.exists():print('Previous validation preserved; current check passes.')
 else:dump(p,result)
 print({k:v for k,v in result.items() if k!='cache_hashes'})
if __name__=='__main__':main()

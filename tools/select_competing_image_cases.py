"""Freeze E045 selected training cases and permissible image envelopes."""
import sys,math
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz,prior_checks
from src.statistics.competing_image_cases import select,RELATIONS

def main():
 out=ROOT/'results/E045/v1';assert not out.exists();reg=load('data/metadata/E045_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];priors=prior_checks();records={(r['view'],r['locus_id']):r for r in readgz('results/E030/v1/records.jsonl.gz')};split=load('data/metadata/folio_split.json');frame=[]
 for e in readgz('results/E044/v1/events.jsonl.gz'):
  if e['source']!='ZL' or e['relation'] not in RELATIONS:continue
  z=records['ZL|strict-v1',e['locus_id']];it=records['IT|strict-v1',e['locus_id']];assert z['split']==it['split']=='train' and split[e['folio_group']]['split']=='train';agreement=z['tokens']==it['tokens'];why=list(e['exclusions'])+([] if e['boundary_compatible'] else ['canonical_boundary'])+([] if agreement else ['locus_witness_disagreement']);frame.append(dict(e,included=not why,selection_exclusions=why,witness_full_locus_agreement=agreement))
 chosen=select(frame);lookup={e['id']:e for e in frame};canvases=load('data/metadata/yale_canvases.json')['canvases'];oldmaps={m['page']:m for m in load('results/E034/v1/mapping.json')['mappings']};oldcases=load('results/E033/v1/selection.json')['cases'];oldloci={c['event']['locus_id'] for c in oldcases if c['event']};oldpages=set(load('data/metadata/E033_visual_exposure.json')['viewed_main_pages'])|set(oldmaps);cases=[];mappings={}
 for slot in chosen['slots']:
  if slot['event_id'] is None:cases.append(dict(slot,event=None,mapping_status='empty_slot'));continue
  e=lookup[slot['event_id']];page=e['page'];z=records['ZL|strict-v1',e['locus_id']];it=records['IT|strict-v1',e['locus_id']];assert [v['split'] for v in split.values() if page in v['pages']]==['train'];cc=[c for c in canvases if c['label']=={'none':[page[1:]]}]
  if len(cc)==1:
   c=cc[0];w,h=c['width'],c['height'];m=dict(status='exact_single_canvas',page=page,canvas=c,viewing_envelope=[math.ceil(.08*w),math.ceil(.04*h),math.floor(.92*w),math.floor(.96*h)],documented_surfaces={page:dict(folio_group=e['folio_group'],split='train')},mask_basis='fixed conservative ordinary-page envelope, not verified physical boundary')
  elif page in oldmaps:
   old=oldmaps[page];assert all(x['split']=='train' and split[x['folio_group']]['split']=='train' for x in old['documented_surfaces'].values());m=dict(status='existing_documented_crosswalk',page=page,canvas=old['canvas'],viewing_envelope=old['viewing_envelope'],documented_surfaces=old['documented_surfaces'],mask_basis='unchanged E034 documented crosswalk and frozen envelope',source_mapping='results/E034/v1/mapping.json')
  else:m=dict(status='unresolved_mapping',page=page,canvas=None,viewing_envelope=None)
  mappings[page]=m;cases.append(dict(slot,event=e,source_loci={'ZL':z,'IT':it},mapping_status=m['status'],prior_page_viewed=page in oldpages,prior_selected_locus=e['locus_id'] in oldloci))
 out.mkdir(parents=True);savegz(out/'frame.jsonl.gz',frame);paths=[reg['protocol'],'data/metadata/E045_preregistration.json',reg['prior_seal'],'results/E044/v1/events.jsonl.gz','results/E044/v1/ambiguity.jsonl.gz','results/E030/v1/records.jsonl.gz','data/metadata/folio_split.json','data/metadata/yale_canvases.json','results/E034/v1/mapping.json','results/E033/v1/selection.json','data/metadata/E033_visual_exposure.json','data/metadata/E034_visual_exposure.json','src/statistics/competing_image_cases.py','tools/select_competing_image_cases.py','tests/test_competing_image_cases.py'];sel=dict(status='frozen_before_pixels',created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(priors),frame_sha256=sha(out/'frame.jsonl.gz'),frame_rows=len(frame),included_rows=sum(e['included'] for e in frame),exclusions=dict(Counter(x for e in frame for x in e['selection_exclusions'])),candidate_groups={k:v for k,v in chosen.items() if k!='slots'},cases=cases,mappings=mappings,unique_occurrences=len({c['event']['occurrence_id'] for c in cases if c['event']}),unique_pages=len(mappings),unique_loci=len({c['event']['locus_id'] for c in cases if c['event']}),main_holdout_used=False)
 dump(out/'selection.json',sel);dump(ROOT/'data/metadata/E045_case_freeze.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selection='results/E045/v1/selection.json',sha256=sha(out/'selection.json'),new_pixels_viewed=False))
 for c in cases:
  e=c['event'];print(c['slot'],(e['locus_id'],e['token_index'],e['token'],e['line_role']) if e else None,c['mapping_status'])
 print('frame',len(frame),'included',sel['included_rows'],'unique occurrences/pages/loci',sel['unique_occurrences'],sel['unique_pages'],sel['unique_loci'])
if __name__=='__main__':main()

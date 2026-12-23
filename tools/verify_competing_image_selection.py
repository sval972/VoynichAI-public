"""Independent E045 source, selection and mapping verification before interpretation."""
import sys,hashlib,math,subprocess
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E045/v1';r=load(out/'selection.json');reg=load('data/metadata/E045_preregistration.json');freeze=load('data/metadata/E045_case_freeze.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha(freeze['selection'])==freeze['sha256'];assert reg['frozen_utc']<r['created_utc']<freeze['frozen_utc'];assert not r['main_holdout_used'];prior=prior_checks()
for p,h in r['hashes'].items():assert sha(p)==h,p
assert sha(out/'frame.jsonl.gz')==r['frame_sha256'];rows={(x['view'],x['locus_id']):x for x in readgz('results/E030/v1/records.jsonl.gz')};frame=readgz(out/'frame.jsonl.gz');expected=[];split=load('data/metadata/folio_split.json')
for e in readgz('results/E044/v1/events.jsonl.gz'):
 if e['source']!='ZL' or e['relation'] not in ['RM','LM','IIN_M']:continue
 z=rows['ZL|strict-v1',e['locus_id']];it=rows['IT|strict-v1',e['locus_id']];assert z['split']==it['split']==split[e['folio_group']]['split']=='train';same=z['tokens']==it['tokens'];reasons=e['exclusions']+([] if e['boundary_compatible'] else ['canonical_boundary'])+([] if same else ['locus_witness_disagreement']);expected.append(dict(e,included=not reasons,selection_exclusions=reasons,witness_full_locus_agreement=same))
assert frame==expected;assert r['frame_rows']==len(frame) and r['included_rows']==sum(x['included'] for x in frame);assert r['exclusions']==dict(Counter(q for x in frame for q in x['selection_exclusions']))
def h(key):return hashlib.sha256(('E045-v1|'+key).encode('utf-8')).hexdigest(),key
def choose(g,side,role):return sorted([e for e in g if e['side']==side and e['line_role']==role],key=lambda e:h('event|'+e['id']))[0]['id']
groups=defaultdict(list);byid={e['id']:e for e in frame}
for e in frame:
 if e['included']:groups[e['relation'],e['base'],e['folio_group']].append(e)
slot_ids={};pairs={};reverse=[]
for rel in ['RM','LM','IIN_M']:
 keys=[k for k,g in groups.items() if k[0]==rel and {('A','interior'),('B','last')}<={(e['side'],e['line_role']) for e in g}];keys=sorted(keys,key=lambda k:h('pair|'+'|'.join(k)));pairs[rel]=[dict(key=list(k),rank=h('pair|'+'|'.join(k))[0]) for k in keys]
 for side,role,suffix in [('A','interior','A'),('B','last','M')]:slot_ids['P_'+rel+'_'+suffix]=choose(groups[keys[0]],side,role) if keys else None
anchors=defaultdict(list)
for k,g in groups.items():
 a=[e for e in g if e['side']=='A']
 for b in [e for e in g if e['side']=='B']:
  if a:anchors[b['occurrence_id']].append((b,a,k))
ac=[]
for oid,proposals in anchors.items():
 words=sorted({a[0]['token'] for _,a,_ in proposals})
 if len(words)>=2:ac.append(dict(occurrence_id=oid,event_ids=sorted(b['id'] for b,_,_ in proposals),proposals=sorted([dict(relation=k[0],base=k[1],folio_group=k[2],counterpart=a[0]['token'],partner_ids=sorted(e['id'] for e in a)) for b,a,k in proposals],key=lambda p:(p['counterpart'],p['relation'])),distinct_counterparts=words,rank=h('ambiguous|'+oid)[0]))
ac.sort(key=lambda a:h('ambiguous|'+a['occurrence_id']));a=ac[0] if ac else None;slot_ids['A_M']=min(a['event_ids'],key=lambda i:h('event|'+i)) if a else None
for n in range(3):
 w=a['distinct_counterparts'][n] if a and n<len(a['distinct_counterparts']) else None;ids={i for p in a['proposals'] if p['counterpart']==w for i in p['partner_ids']} if w else set();slot_ids['A_'+str(n+1)]=min(ids,key=lambda i:h('event|'+i)) if ids else None
keys=sorted([k for k,g in groups.items() if {('B','interior'),('A','last')}<={(e['side'],e['line_role']) for e in g}],key=lambda k:h('reverse|'+'|'.join(k)));reverse=[dict(key=list(k),rank=h('reverse|'+'|'.join(k))[0]) for k in keys]
for side,role,suffix in [('B','interior','M'),('A','last','A')]:slot_ids['R_'+suffix]=choose(groups[keys[0]],side,role) if keys else None
assert r['candidate_groups']==dict(pair_candidates=pairs,ambiguous_candidates=ac,reverse_candidates=reverse);assert {c['slot']:c['event_id'] for c in r['cases']}==slot_ids
canvases=load('data/metadata/yale_canvases.json')['canvases'];oldmap={m['page']:m for m in load('results/E034/v1/mapping.json')['mappings']};priorcases=load('results/E033/v1/selection.json')['cases'];oldloci={c['event']['locus_id'] for c in priorcases if c['event']};oldpages=set(load('data/metadata/E033_visual_exposure.json')['viewed_main_pages'])|set(oldmap)
for c in r['cases']:
 if c['event_id'] is None:assert c['event'] is None;continue
 e=byid[c['event_id']];assert c['event']==e and e['included'];assert c['source_loci']=={s:rows[s+'|strict-v1',e['locus_id']] for s in ['ZL','IT']};assert c['prior_selected_locus']==(e['locus_id'] in oldloci) and c['prior_page_viewed']==(e['page'] in oldpages);m=r['mappings'][e['page']];assert c['mapping_status']==m['status'];assert [x['split'] for x in split.values() if e['page'] in x['pages']]==['train']
for page,m in r['mappings'].items():
 cc=[c for c in canvases if c['label']=={'none':[page[1:]]}]
 if len(cc)==1:
  c=cc[0];w,ht=c['width'],c['height'];assert m['status']=='exact_single_canvas' and m['canvas']==c and m['viewing_envelope']==[math.ceil(.08*w),math.ceil(.04*ht),math.floor(.92*w),math.floor(.96*ht)]
 elif page in oldmap:
  old=oldmap[page];assert m['status']=='existing_documented_crosswalk' and m['canvas']==old['canvas'] and m['viewing_envelope']==old['viewing_envelope'] and m['documented_surfaces']==old['documented_surfaces'];assert all(x['split']==split[x['folio_group']]['split']=='train' for x in m['documented_surfaces'].values())
 else:assert m['status']=='unresolved_mapping' and m['canvas'] is None and m['viewing_envelope'] is None
assert r['unique_occurrences']==len({c['event']['occurrence_id'] for c in r['cases'] if c['event']});assert r['unique_loci']==len({c['event']['locus_id'] for c in r['cases'] if c['event']});assert r['unique_pages']==len(r['mappings'])
p=subprocess.run([sys.executable,'-m','unittest','tests.test_competing_image_cases'],cwd=ROOT,capture_output=True,text=True);assert p.returncode==0,p.stdout+p.stderr;(out/'selection_tests.log').write_text(p.stdout+p.stderr,encoding='utf-8');v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),frame_rows=len(frame),slots=len(slot_ids),scientific_tests=7,verifier_sha256=sha('tools/verify_competing_image_selection.py'));assert not (out/'selection_validation.json').exists();dump(out/'selection_validation.json',v);print(v)

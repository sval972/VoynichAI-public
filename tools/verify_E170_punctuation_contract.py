from pathlib import Path
from datetime import datetime,timezone
from xml.dom import minidom
from collections import Counter
import sys,subprocess,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E170/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E170_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 33 tests' in x.stderr;alphabet=[None,32]+list(range(1488,1515))+[0xfb4f,39,58];assert alphabet==r['alphabet32'];allowed=set(alphabet[1:]);summaries=[];added=[];retained=[];spanchecks=0
for source in load('results/E160/v1/acquired_sources.json'):
 g=source['source_id'];assert source['role']=='FIT';raw=Path(source['XML']['path']).read_bytes();assert b'<!DOCTYPE' not in raw;nodes=minidom.parseString(raw).getElementsByTagNameNS('*','TextLine');old=load(f'results/E160/v1/{g}/line_contract.json');rows=load(O/(g+'_qualification.json'));assert len(nodes)==len(old)==len(rows);eligible=ready=extra=refs=0
 for i,(node,c,row) in enumerate(zip(nodes,old,rows)):
  strings=node.getElementsByTagNameNS('*','String');values=[z.getAttribute('CONTENT') for z in strings];assert values==[z['content'] for z in c['source_strings']]
  for xml,z in zip(strings,c['source_strings']):
   literal=raw[z['content_byte_start']:z['content_byte_end']].decode('utf-8');assert literal==z['raw_content_utf8'];q=z['quote'];decoded=minidom.parseString(('<x CONTENT='+q+literal+q+'/>').encode('utf-8')).documentElement.getAttribute('CONTENT');assert decoded==xml.getAttribute('CONTENT');spanchecks+=1
  if len(values)!=1:e=dict(eligible=False,reasons=['requires_exactly_one_String'],target=None,codepoints=None)
  else:
   target=values[0];cps=list(map(ord,target));reasons=[]
   if set(target)&set('<>[]()/'):reasons.append('editorial_or_fantasy_marker')
   unknown=sorted(set(cps)-allowed)
   if unknown:reasons.append('outside_declared_punctuation_export_alphabet')
   if not any(1488<=n<=1514 or n==0xfb4f for n in cps):reasons.append('no_letter_content')
   e=dict(eligible=not reasons,reasons=reasons,target=target,codepoints=cps,unknown_codepoints=[f'U+{n:04X}' for n in unknown])
  x0,y0,x1,y1=c['source_raster_box'];width=max(1,round((x1-x0)*32/(y1-y0)));T=(width+1)//2;required=len(e['codepoints'])+sum(e['codepoints'][j]==e['codepoints'][j-1] for j in range(1,len(e['codepoints']))) if e['eligible'] else None;reasons=list(e['reasons'])
  if not c['geometry_ready']:reasons.append('geometry_not_ready')
  if width>1024:reasons.append('width_cap')
  if required is not None and T<required:reasons.append('infeasible_CTC_target')
  result=dict(eligibility=e,original_source_box=c['source_raster_box'],resized_width=width,T=T,minimum_steps=required,evaluation_ready=not reasons,reasons=reasons,source_labels_changed=False);assert row==dict(source=g,index=i,line_id=node.getAttribute('ID'),original_eligibility=c['eligibility'],original_evaluation_ready=c['evaluation_ready'],original_geometry_ready=c['geometry_ready'],qualification=result);eligible+=e['eligible'];ready+=not reasons;extra+=(not reasons and not c['evaluation_ready']);refs+=len(e['codepoints']) if not reasons else 0
  if c['evaluation_ready']:assert not reasons and e['codepoints']==c['target_codepoints'];retained.append(g+':'+str(i))
  elif not reasons:added.append(dict(source=g,index=i,line_id=node.getAttribute('ID'),target_codepoints=e['codepoints'],T=T))
 summaries.append(dict(source=g,lines=len(rows),original_ready=sum(z['evaluation_ready'] for z in old),new_contract_eligible=eligible,new_contract_ready=ready,added_ready=extra,new_contract_target_codepoints=refs))
assert load(O/'source_summaries.json')==summaries and load(O/'added_ready_rows.json')==added and load(O/'retained_original_rows.json')==retained and len(retained)==92;anchors=load(O/'documentary_anchors.json');assert len(anchors)==5
for a in anchors:
 assert sha(a['path'])==a['source_sha256'];text=Path(a['path']).read_bytes().decode('utf-8');span=text[a['character_start']:a['character_end']];assert span.startswith(a['start_marker']) and hashlib.sha256(span.encode('utf-8')).hexdigest()==a['span_utf8_sha256'];assert span.endswith(a['end_marker']) or (a['claim']=='general_markup' and a['character_end']==len(text));assert a['interpretation_is_documentary']
s=load(O/'summary.json');assert s['full_completed'] and s['sources']==4 and s['lines']==194 and s['original_ready_rows']==92 and s['new_contract_ready_rows']==sum(z['new_contract_ready'] for z in summaries) and s['added_ready_rows']==len(added) and s['primary_pass']==all(z['new_contract_ready']>=10 for z in summaries) and s['alphabet32']==alphabet and s['old_export_view_unchanged'];
for name in ('source_labels_changed','new_pixels_loaded','new_features_computed','glyph_truth_certified','atypical_final_policy_certified','rights_gate_upgraded','CAL_source_CONTENT_or_pixels_parsed','FINAL_unselected_author_test_native_exposed'):assert not s[name]
assert s['model_updates']==0;prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=33,independent_DOM_rows=194,original_raw_spans_verified=spanchecks,independent_qualification_rows=194,old_eligible_rows_retained=92,added_rows_verified=len(added),documentary_anchor_spans_verified=5,documentary_judgments_not_machine_certified=True,prior_unique_hash_checks=len(prior),source_labels_changed=False,model_updates=0,CAL_source_CONTENT_or_pixels_parsed=False));print(load(O/'validation.json'))

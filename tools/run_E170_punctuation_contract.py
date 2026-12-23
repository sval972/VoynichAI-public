from pathlib import Path
from datetime import datetime,timezone
import sys,time,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.punctuation_export import qualify_metadata,ALPHABET32
O=Path('results/E170/v1');assert not (O/'summary.json').exists();r=load('data/metadata/E170_preregistration.json');assert sha(r['protocol'])==r['sha256'] and list(ALPHABET32)==r['alphabet32']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();sources=[];allrows=[];new=[];old=[]
for s in load('results/E160/v1/acquired_sources.json'):
 g=s['source_id'];assert s['role']=='FIT';contracts=load(f'results/E160/v1/{g}/line_contract.json');rows=[]
 for c in contracts:
  result=qualify_metadata(c['source_strings'],c['geometry_ready'],c['source_raster_box']);cps=[ord(v) for v in c['source_strings'][0]['content']] if len(c['source_strings'])==1 else None;assert result['eligibility']['codepoints']==cps
  if c['evaluation_ready']:assert result['evaluation_ready'] and result['eligibility']['codepoints']==c['target_codepoints'];old.append(g+':'+str(c['index']))
  row=dict(source=g,index=c['index'],line_id=c['line_id'],original_eligibility=c['eligibility'],original_evaluation_ready=c['evaluation_ready'],original_geometry_ready=c['geometry_ready'],qualification=result);rows.append(row);allrows.append(row)
  if result['evaluation_ready'] and not c['evaluation_ready']:new.append(dict(source=g,index=c['index'],line_id=c['line_id'],target_codepoints=cps,T=result['T']))
 dump(O/(g+'_qualification.json'),rows);sources.append(dict(source=g,lines=len(rows),original_ready=sum(z['original_evaluation_ready'] for z in rows),new_contract_eligible=sum(z['qualification']['eligibility']['eligible'] for z in rows),new_contract_ready=sum(z['qualification']['evaluation_ready'] for z in rows),added_ready=sum(z['qualification']['evaluation_ready'] and not z['original_evaluation_ready'] for z in rows),new_contract_target_codepoints=sum(len(z['qualification']['eligibility']['codepoints']) for z in rows if z['qualification']['evaluation_ready'])))
anchors=[]
for page,start_marker,end_marker,claim in [(2,'Some additional features','3.2','general_markup'),(2,'fantasy characters.','by a single slash, see Fig. 5.','fantasy_slash'),(3,'Punctuation Two punctuation marks','Abbreviation dots','colon_and_unspecified_high_point'),(3,'Abbreviation dots','Overwriting','apostrophe_unexpanded_abbreviations'),(3,'Overwriting','The transcription models','overwriting_markup')]:
 p=Path(f'data/processed/E099_source_reading/page_{page:02d}.txt');text=p.read_bytes().decode('utf-8');a=text.find(start_marker);assert a>=0
 if end_marker=='3.2':b=len(text) # page2 continues across layout and into the next page
 else:b=text.find(end_marker,a)+len(end_marker);assert b>=a+len(start_marker)
 span=text[a:b];anchors.append(dict(claim=claim,page=page,path=p.as_posix(),source_sha256=sha(p),character_start=a,character_end=b,span_utf8_sha256=hashlib.sha256(span.encode('utf-8')).hexdigest(),start_marker=start_marker,end_marker=end_marker,interpretation_is_documentary=True))
assert len(allrows)==194 and len(old)==92;dump(O/'documentary_anchors.json',anchors);dump(O/'source_summaries.json',sources);dump(O/'added_ready_rows.json',new);dump(O/'retained_original_rows.json',old);dump(O/'summary.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),full_completed=True,sources=4,lines=194,original_ready_rows=92,new_contract_ready_rows=sum(z['new_contract_ready'] for z in sources),added_ready_rows=len(new),primary_pass=all(z['new_contract_ready']>=10 for z in sources),alphabet32=list(ALPHABET32),old_export_view_unchanged=True,source_labels_changed=False,new_pixels_loaded=False,new_features_computed=False,model_updates=0,glyph_truth_certified=False,atypical_final_policy_certified=False,rights_gate_upgraded=False,CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'))

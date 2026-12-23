from pathlib import Path
from collections import Counter
import sys,gzip,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E516_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E516/v1');o.mkdir(parents=True,exist_ok=False);segments=[];dispositions=[]
for c in load('results/E511/v1/cases.json'):
 assert c['folder']['role']=='PRIOR_TRAIN';i=c['case'];r=load(f'results/E515/v1/case_{i}_full_projection.json')['result']
 for b in r['blocks']:
  base=dict(case=i,block_ordinal=b['block_ordinal'],source_path=c['body']['raw_path'],source_sha256=c['body']['sha256'],source_identity=c['folder']['source_identity']+':'+c['selected']['path']+':'+c['selected']['sha'],role='PRIOR_TRAIN',group_id=c['folder']['group_id'],source_line_ordinals=b['source_line_ordinals'])
  keep=b['status']=='ACCEPTED_STRUCTURAL_FORM' and b['comment_vs_reconstruction']=='EXACT_SOURCE_LAYER_AGREEMENT'
  reason='SELECTED_EXACT_LAYER_AGREEMENT' if keep else 'EXCLUDED_LAYER_DIFFERENCE' if b['status']=='ACCEPTED_STRUCTURAL_FORM' else 'EXCLUDED_'+b['status'];dispositions.append(dict(**base,disposition=reason,kept=keep))
  if keep:
   text=b['reconstructed_FORM_text'];assert text==b['comment_text'];segments.append(dict(**base,provided_sentence_id=b['provided_sentence_id'],view=p['view'],literal_text=text,text_UTF8_sha256=hashlib.sha256(text.encode('utf8')).hexdigest(),surface_FORM_tokens=[t['FORM'] for t in b['surface_tokens']],no_join_across_blocks=True,not_original_orthography_or_independent_confirmation=True))
assert len(segments)==522;body=''.join(json.dumps(s,ensure_ascii=False,separators=(',',':'))+'\n' for s in segments).encode('utf8');(o/'strict_context_segments.jsonl.gz').write_bytes(gzip.compress(body,mtime=0));dump(o/'all_block_dispositions.json',dispositions);dump(o/'summary.json',dict(status='pass_execution',sources=8,sources_with_segments=len(set(s['case'] for s in segments)),segments=522,surface_FORM_tokens=sum(len(s['surface_FORM_tokens']) for s in segments),literal_codepoints=sum(len(s['literal_text']) for s in segments),dispositions=dict(Counter(d['disposition'] for d in dispositions)),source_family_groups=len(set(s['group_id'] for s in segments)),not_independent_trials=True,prior_not_trained=True,no_known_control_or_protected_values_added=True));print(load(o/'summary.json'),flush=True)

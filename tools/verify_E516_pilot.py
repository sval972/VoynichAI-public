from pathlib import Path
import sys,gzip,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E516_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E516_output_binding_v1.json')['bindings']);o=Path('results/E516/v1');segments=[json.loads(line) for line in gzip.decompress((o/'strict_context_segments.jsonl.gz').read_bytes()).decode('utf8').splitlines()];dispositions=load(o/'all_block_dispositions.json');expected=[];disp=[]
for c in load('results/E511/v1/cases.json'):
 for b in load(f"results/E515/v1/case_{c['case']}_full_projection.json")['result']['blocks']:
  base=dict(case=c['case'],block_ordinal=b['block_ordinal'],source_path=c['body']['raw_path'],source_sha256=c['body']['sha256'],source_identity=c['folder']['source_identity']+':'+c['selected']['path']+':'+c['selected']['sha'],role='PRIOR_TRAIN',group_id=c['folder']['group_id'],source_line_ordinals=b['source_line_ordinals']);assert c['folder']['role']=='PRIOR_TRAIN'
  keep=b['status']=='ACCEPTED_STRUCTURAL_FORM' and b['comment_text']==b['reconstructed_FORM_text'];reason='SELECTED_EXACT_LAYER_AGREEMENT' if keep else 'EXCLUDED_LAYER_DIFFERENCE' if b['status']=='ACCEPTED_STRUCTURAL_FORM' else 'EXCLUDED_'+b['status'];disp.append(dict(**base,disposition=reason,kept=keep))
  if keep:
   text=b['comment_text'];expected.append(dict(**base,provided_sentence_id=b['provided_sentence_id'],view='STRICT_LAYER_AGREEMENT_V1',literal_text=text,text_UTF8_sha256=hashlib.sha256(text.encode('utf8')).hexdigest(),surface_FORM_tokens=[s['FORM'] for s in b['surface_tokens']],no_join_across_blocks=True,not_original_orthography_or_independent_confirmation=True))
assert expected==segments and disp==dispositions and len(expected)==522 and len({(s['case'],s['block_ordinal']) for s in segments})==522
dump(o/'independent_pilot_projection_audit.json',dict(status='pass',segments=522,all_dispositions=len(disp),all_literal_text_source_identities_checked=True,no_cross_block_join=True,all_sources_frozen_TRAIN=True,no_control_or_protected_values_added=True))

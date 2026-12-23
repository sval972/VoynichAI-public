from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E680_evaluation_output_freeze.json')['bindings']);before=read('results/E678/v1/SOURCE/all_body_line_lattices.jsonl.gz');after=read('results/E680/v1/SOURCE/all_body_line_lattices.jsonl.gz');old_e=read('results/E678/v1/EVALUATION/all_target_comparisons.jsonl.gz');new_e=read('results/E680/v1/EVALUATION/all_target_comparisons.jsonl.gz');assert len(before)==len(after)==len(old_e)==len(new_e)==1769;rows=[];oldcomplete=0;newcomplete=0;matrix=collections.Counter()
for a,b,c,d in zip(before,after,old_e,new_e,strict=True):
    assert a['row_index']==b['row_index']==c['row_index']==d['row_index'] and a['parent_pair']==b['parent_pair']==c['parent_pair']==d['parent_pair'];assert a['source_fields']==b['source_fields'] and a['cipher_source_bytes']==b['cipher_source_bytes'] and a['cipher_raw_utf8_text']==b['cipher_raw_utf8_text'];preserved=None
    if not a['lattice']['any_reachable_unknown']:oldcomplete+=1;assert a['lattice']==b['lattice'] and a['source_projected_summary']==b['source_projected_summary'] and c==d;preserved=True
    became=a['lattice']['any_reachable_unknown'] and not b['lattice']['any_reachable_unknown'];newcomplete+=int(became);matrix[c['result']['status']+' -> '+d['result']['status']]+=1;rows.append(dict(row_index=a['row_index'],parent_pair=a['parent_pair'],old_status=c['result']['status'],new_status=d['result']['status'],previously_literal_identical=preserved,newly_fully_literal=became))
out=Path('results/E680/v1/BASELINE');out.mkdir(exist_ok=False);savegz(out/'all_paired_rows.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,rows=1769,previously_literal_rows_identical=oldcomplete,newly_fully_literal_rows=newcomplete,status_transition_counts=dict(matrix),no_original_results_changed=True));print(dict(old_complete_preserved=oldcomplete,new_complete=newcomplete,matrix=dict(matrix)))

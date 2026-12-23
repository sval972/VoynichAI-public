from pathlib import Path
from copy import deepcopy
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.published_table_bridge import join_supplied_tables
from src.corpus.supplied_alias_extension import extend_unmapped
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','source_code_freeze','channel_output_freeze']:verify_bindings(load('data/metadata/E682_'+n+'.json')['bindings'])
assert not Path('cache/E682_STOP_AFTER_CURRENT_STAGE').exists();cells={r['cell_id']:r for r in read('results/E682/v1/CHANNEL/all_caption_cells.jsonl.gz')};original=load('results/E676/v1/ASSOCIATION_V2/source_key_rows.json');rows=[]
for old in original:
    cell=cells[old['label_cell']];obs=cell['observation'];assert old['observed_label_text']==obs['all_extracted_text'] and old['label_verified']==obs['strict_all_text_matches'];row=deepcopy(old);row.update(observed_label_text=obs['black_instruction_text'],label_verified=obs['black_caption_matches'],strict_all_text_label=old['observed_label_text'],strict_all_text_label_verified=old['label_verified'],label_evidence_policy='CONDITIONAL_BLACK_FILL_INSTRUCTION_CHANNEL_NOT_VISIBILITY_PROOF',caption_cell_reference=cell['cell_id'],classified_source_operations=obs['classified_operations']);rows.append(row)
trans=load('results/E676/v1/ASSOCIATION_V2/source_transcription_pairs.json');samefont=join_supplied_tables(trans,rows);proofs=load('results/E679/v1/COMPARISON_V2/qualified_program_aliases.json');units=read('results/E679/v1/FONTS_V2/all_used_units.jsonl.gz');bridge=extend_unmapped(samefont,rows,proofs,units);key={e['source_pair']['code_label']:e['supplied_values'] for e in bridge['entries'] if e['status']=='RECONSTRUCTED_SUPPLIED_VALUES'};oldkey=load('results/E680/v1/BRIDGE/supplied_code_relation.json');diff=[]
def semantic(values):return sorted({(v['kind'],v['value'],v['key_row']) for v in values})
for code in sorted(set(key)|set(oldkey)):
    if semantic(key.get(code,[]))!=semantic(oldkey.get(code,[])):diff.append(dict(source_code=code,old_semantic_values=semantic(oldkey.get(code,[])),new_semantic_values=semantic(key.get(code,[]))))
out=Path('results/E682/v1/BRIDGE');out.mkdir(exist_ok=False);dump(out/'conditional_key_rows.json',rows);dump(out/'same_font_bridge.json',samefont);dump(out/'one_alias_supplied_bridge.json',bridge);dump(out/'supplied_code_relation.json',key);dump(out/'source_semantic_differences.json',diff);dump(out/'summary.json',dict(all_complete=True,conditional_black_caption=True,value_rows=len(rows),qualified_value_rows=sum(r['label_verified'] for r in rows),strict_failed_rows_retained=[r['row'] for r in rows if not r['strict_all_text_label_verified']],mapped_source_codes=len(key),entry_statuses=dict(collections.Counter(e['status'] for e in bridge['entries'])),changed_source_codes=[r['source_code'] for r in diff],no_body_or_answer_evaluation=True,no_physical_visibility_or_recovered_key_claim=True));print(load(out/'summary.json'))

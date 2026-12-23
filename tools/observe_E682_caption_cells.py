from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.caption_instruction_channel import observe_cell
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','source_code_freeze']:verify_bindings(load('data/metadata/E682_'+n+'.json')['bindings'])
check_guard('E682_CAPTION_CHANNEL_QUALIFICATION');assert load('results/E682/v1/QUALIFICATION/summary.json')['all_complete'];assert not Path('cache/E682_STOP_AFTER_CURRENT_STAGE').exists();paint={r['operation_index']:r for r in read('results/E681/v1/SOURCE_V2/all_page7_text_paint_states.jsonl.gz')};expected={r['row']:r['printed'] for r in load('data/metadata/E676_table_cell_annotations.json')['key_value_rows']};rows=[]
for cell in read('results/E676/v1/ASSOCIATION_V2/all_table_cells.jsonl.gz'):
    if cell['pdf_page']!=7 or cell['column']!=0:continue
    records=[paint[r['operation_index']] for r in cell['operator_references']];observation=observe_cell(records,expected.get(cell['row']));assert observation['all_extracted_text']==cell['printed_text'];rows.append(dict(cell_id=cell['cell_id'],row=cell['row'],original_strict_cell=cell,source_paint_records=records,observation=observation))
assert len(rows)==36 and sum(len(r['source_paint_records']) for r in rows)==78;out=Path('results/E682/v1/CHANNEL');out.mkdir(exist_ok=False);savegz(out/'all_caption_cells.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,cells=36,source_operations=78,channel_counts=dict(collections.Counter(c['channel'] for r in rows for c in r['observation']['classified_operations'])),strict_qualified_value_rows=sum(r['row']>0 and r['observation']['strict_all_text_matches'] for r in rows),black_qualified_value_rows=sum(r['row']>0 and r['observation']['black_caption_matches'] for r in rows),unknown_operations=sum(len(r['observation']['unqualified_operation_indices']) for r in rows),no_visibility_or_answer_claim=True));print(load(out/'summary.json'))

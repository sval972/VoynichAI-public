from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from src.corpus.supplied_context_lattice import match_literal_lattice
from src.statistics.answer_count_projection import project_string
from tools.run_positional_inventory import load,dump,savegz
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','source_code_freeze','source_output_freeze']:verify_bindings(load('data/metadata/E680_'+n+'.json')['bindings'])
assert load('results/E680/v1/SOURCE/summary.json')['status']=='COMPLETE';cfg=load('data/metadata/E680_preregistration.json');sources=read('results/E680/v1/SOURCE/all_body_line_lattices.jsonl.gz');targets=read('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz');assert len(sources)==len(targets)==1769;rows=[];started=time.monotonic();complete=True
def fold(s):return project_string(s,'LETTER_LITERAL_FOLD_V1')
for source,answer in zip(sources,targets,strict=True):
    if Path(cfg['stop_marker']).exists() or time.monotonic()-started>cfg['phase_seconds']:complete=False;break
    assert source['row_index']==answer['row_index'] and source['parent_pair']==answer['parent_pair'];target=answer['answer_views']['LETTER_LITERAL_FOLD_V1']['projected_text'];result=match_literal_lattice(source['lattice'],target,fold);ss=source['source_projected_summary'];unique=(ss['projected_uniqueness']=='SINGLETON');direct=None if not unique else ss['witness_projected_strings'][0]==target
    if unique:assert direct==(result['status']=='SUPPLIED_LITERAL_RELATION_COMPATIBLE')
    rows.append(dict(row_index=source['row_index'],parent_pair=source['parent_pair'],answer_view='LETTER_LITERAL_FOLD_V1',projected_target=target,result=result,source_projected_uniqueness=ss['projected_uniqueness'],source_only_singleton_equals_target=direct))
out=Path('results/E680/v1/EVALUATION');out.mkdir(exist_ok=False);savegz(out/'all_target_comparisons.jsonl.gz',rows);summary=dict(status='COMPLETE' if complete else 'CENSORED',rows=len(rows),status_counts=dict(collections.Counter(r['result']['status'] for r in rows)),singleton_counts=dict(collections.Counter('EXACT' if r['source_only_singleton_equals_target'] else 'MISMATCH' for r in rows if r['source_only_singleton_equals_target'] is not None)),all_denominator_rows_retained=complete and len(rows)==1769,no_source_key_or_rule_changed=True,seconds=time.monotonic()-started);dump(out/'summary.json',summary);print(summary)

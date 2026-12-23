from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load,sha
root=Path.cwd().resolve();failed=root/'papers/boundary_prediction/v0.2';kept=root/'papers/boundary_prediction/v0.2_build_v1_failed'
assert failed.resolve().is_relative_to(root) and kept.resolve().is_relative_to(root)
assert failed.is_dir() and not list(failed.iterdir()) and not kept.exists()
failed.rename(kept)
dump(kept/'failure.json',dict(kind='template_coverage_assertion',guard='logs/storage_resume_2026_10_03/E717_build_v1_guard.json',no_manuscript_or_figure_written=True,partial_results='results/E717/v1'))
template=Path('experiments/E717_manuscript_template_v02.md').read_text(encoding='utf8')
template=template.replace('Table7 shows both primary information endpoints for all reference cells.', 'Table7 shows both primary information endpoints for all {{N:reference_cells}} reference cells.')
template=template.replace('The reference cells are overlapping sensitivity views, not independent', 'Within-class excess spans {{N:within_excess_min}}–{{N:within_excess_max}} bits per boundary.\nThe reference cells are overlapping sensitivity views, not independent')
template=template.replace('results/E717/v1/','results/E717/v2/')
dest=Path('experiments/E717_manuscript_template_v02_build_v2.md');assert not dest.exists();dest.write_text(template,encoding='utf8')
code=Path('tools/build_E717_boundary_v02.py').read_text(encoding='utf8')
code=code.replace('E717_code_freeze.json','E717_code_v2_freeze.json').replace("results/E717/v1","results/E717/v2").replace('E717_manuscript_template_v02.md','E717_manuscript_template_v02_build_v2.md')
dest=Path('tools/build_E717_boundary_v02_v2.py');assert not dest.exists();dest.write_text(code,encoding='utf8')
paths=['tools/E717_claim_specs.py','tools/build_E717_boundary_v02_v2.py','tools/prepare_E717_manuscript_template.py','experiments/E717_manuscript_template_v02_build_v2.md','tools/repair_E717_template_v2.py']
dest=Path('data/metadata/E717_code_v2_freeze.json');assert not dest.exists();dump(dest,dict(bindings={p:sha(p) for p in paths},change='Add missing reference-cell count and within-class range placeholders; retain v1 partial outputs and original code/template unchanged.',prior_freeze='data/metadata/E717_code_freeze.json'))

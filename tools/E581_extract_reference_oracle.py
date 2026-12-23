from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('tools/verify_E574_known.py').read_text(encoding='utf8');start=source.index('def compatible(');end=source.index("for row in load(out/'summary.json')['rows']:",start);body=source[start:end];target=Path('tools/E581_reference_query_oracle.py');assert not target.exists();target.write_text('from tools.E574_independent_word_relations import word_relation\n'+body,encoding='utf8');binding=Path('data/metadata/E581_reference_oracle_origin.json');assert not binding.exists();dump(binding,dict(source='tools/verify_E574_known.py',source_sha256=sha('tools/verify_E574_known.py'),new_module=target.as_posix(),new_sha256=sha(target),exact_function_body_transfer=True,only_added_import='qualified literal word_relation',no_production_lazy_solver_dependency=True))

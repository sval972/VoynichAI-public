from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
bindings={};outputs={}
for source,dest in [('tools/acquire_E464_indic_catalog.py','tools/acquire_E465_schoenberg_catalog.py'),('tools/verify_E464_catalog.py','tools/verify_E465_catalog.py')]:
    p=Path(dest);assert not p.exists();text=Path(source).read_text(encoding='utf8');bindings[source]=sha(source);text=text.replace('E464','E465').replace('indic_contents.html','0001.html').replace('Indic Manuscripts','Schoenberg').replace('E465_CATALOG_ACQUISITION','E465_SCHOENBERG_ACQUISITION').replace('tools.E465_capped_metadata','tools.E464_capped_metadata').replace('tests.test_E465_capped_metadata','tests.test_E464_capped_metadata');p.write_text(text,encoding='utf8');outputs[dest]=sha(dest)
dump(Path('data/metadata/E465_entrypoint_derivation_v1.json'),dict(original_bindings=bindings,output_bindings=outputs,shared_cap_helpers_tests_preserved=True,changes='Experiment/path/marker/tag strings only, immutable capped-transfer helpers reused'))

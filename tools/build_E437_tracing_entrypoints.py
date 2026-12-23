from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
original={}
for src,dst in [('tools/acquire_E433_annotation_docs.py','tools/acquire_E437_tracing_metadata.py'),('tools/freeze_E433_acquisition.py','tools/freeze_E437_acquisition.py'),('tools/verify_E433_annotation_docs.py','tools/verify_E437_tracing_metadata.py')]:
    original[src]=sha(src);assert not Path(dst).exists();t=Path(src).read_text(encoding='utf8').replace('E433','E437').replace('E437_annotation_docs','E437_tracing_metadata').replace('E437_ANNOTATION_DOCS','E437_TRACING_METADATA').replace('tools.E437_git_blob','tools.E433_git_blob').replace('tests.test_E437_git_blob','tests.test_E433_git_blob')
    if 'verify_' in dst:t=t.replace('<=5','<=2').replace('len(rows)==5','len(rows)==2').replace('PASS_EXACT_5_BLOBS','PASS_EXACT_2_BLOBS')
    t=t.replace('no_images_tables_corpus_interpretation_or_external_code_execution','no_new_images_corpus_glosses_or_external_code_execution').replace('no_tables_images_corpus_glosses_or_external_code_execution','only_fixed_TRAIN_trace_and_transform_tables_no_images_glosses_or_external_code_execution')
    Path(dst).write_text(t,encoding='utf8')
dump(Path('data/metadata/E437_entrypoint_derivation.json'),dict(original_hashes=original,originals_preserved=True,created={p:sha(p) for p in ['tools/acquire_E437_tracing_metadata.py','tools/freeze_E437_acquisition.py','tools/verify_E437_tracing_metadata.py']},separate_experiment_paths_and_two_selected_files=True))

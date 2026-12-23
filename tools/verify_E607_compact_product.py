from pathlib import Path
import sys,runpy,gc
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for p in ['data/metadata/E607_preregistration.json','data/metadata/E607_input_freeze.json','data/metadata/E607_output_freeze.json']:verify_bindings(load(p)['bindings'])
for r in load('results/E607/v1/source_derivation_receipts.json'):
    assert sha(r['source'])==r['source_sha256'];text=Path(r['source']).read_text(encoding='utf8')
    for a,b in r['literal_replacements']:assert a in text;text=text.replace(a,b)
    assert text==Path(r['generated']).read_text(encoding='utf8') and sha(r['generated'])==r['generated_sha256']
for phase in ['BASE','UD']:runpy.run_path('results/E607/v1/generated/verify_'+phase+'.py',run_name='__main__');gc.collect()
a=load('results/E607/v1/BASE/independent_dictionary_product_audit.json');b=load('results/E607/v1/UD/independent_formal_UD_full_key_audit.json');assert a['all_complete'] and b['all_complete'];dump(Path('results/E607/v1/independent_dual_compact_audit.json'),dict(status='pass_both_compact_full_key_qualifications',P1=True,P2=True,P3=True,P4=True,P5=True,questions=559770,base_counts=a['counts'],UD_counts=b['counts'],all_complete=True,derived_sources_exact=True,no_compiler_import_in_auditor=True,no_native_inference=True));print(dict(status='AUDITED_BOTH',questions=559770,base=a['counts'],UD=b['counts']))

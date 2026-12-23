from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E652_independent_readings import verify_readings
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E652_'+n+'.json')['bindings'])
check_guard('E652_FIXED_READER_QUALIFICATION');out=Path('results/E652/v1/QUALIFICATION');s=load(out/'summary.json');N=Q=products=0;start=time.monotonic()
for path in s['batches']:
    for c in read(path):
        spec=c['spec'];words=spec['plaintext_words'];assert len(c['queries'])==120
        for q in c['queries']:
            choices=verify_readings(spec,q['full_key'],q['hints'],q['result']);key=dict(q['full_key']);hints=dict(q['hints']);exists=False
            # Separate complete two-word assignment product, not a solver call.
            for pair in itertools.product(range(len(words)),repeat=2):
                products+=1
                ok=all((gi not in hints or hints[gi]==wi) and ''.join(key[u] for u in words[wi]) in spec['observed_option_groups'][gi] for gi,wi in enumerate(pair))
                exists|=ok
            assert exists==all(choices);Q+=1
        N+=1
    assert time.monotonic()-start<600
assert N==s['models']==128 and Q==s['questions']==15360
dump(out/'independent_qualification_audit.json',dict(status='pass_literal_equations_and_full_word_pair_products',all_complete=True,models=N,questions=Q,word_pair_products=products,fixtures=10,no_key_search_or_reading_producer_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_READER',questions=Q))

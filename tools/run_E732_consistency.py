from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
import sys,time,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.source_sound_lexer import parse_tables,SoundLexer
from src.corpus.annotation_consistency_input import prepare_block
from src.statistics.fixed_word_junction import FixedWordJunction,rotate_first_sound
from tests.test_fixed_word_junction import TestFixedWordJunction
from tests.test_annotation_consistency_input import TestAnnotationConsistencyInput
reg=load('data/metadata/E732_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E732_code_freeze.json')['bindings'])
out=Path('results/E732/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
s=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in [TestFixedWordJunction,TestAnnotationConsistencyInput]);test=unittest.TextTestRunner(stream=s,verbosity=2).run(suite)
dump(out/'scientific_tests.json',dict(tests=test.testsRun,all_complete=test.wasSuccessful(),failures=len(test.failures),errors=len(test.errors),output=s.getvalue()));assert test.wasSuccessful(),s.getvalue()
ledger=load('results/E730/v2/mapping_ledger.json');unit_by_key={r['key']:r['slp1'] for r in ledger['aliases']};sounds=[unit_by_key[k] for k in ledger['sound_keys']];alphabet=sounds+[unit_by_key[k] for k in ledger['marker_keys']]
rules=[dict(id=r['id'],u=r['first'],v=r['second'],w=r['result_ascii_spaceless']) for r in readgz('results/E730/v2/generated_rules.jsonl.gz')];assert len(rules)==1468
system=FixedWordJunction(rules,alphabet);dump(out/'compiled_inventory.json',dict(source_policy='E730_ALL_ASCII_SPACELESS_ROWS_PLUS_OPTION_IDENTITY',alphabet=alphabet,sound_order=sounds,rules=rules,no_full_splitter_or_Rust_parity=True))
old={(r['case'],r['block_ordinal']):r for r in readgz('results/E731/v1/block_readiness.jsonl.gz')};raw=readgz('results/E723/v1/outer_token_pairs.jsonl.gz');blocks=defaultdict(list)
for r in raw:assert r['role']=='PRIOR_TRAIN';blocks[r['case'],r['block_ordinal']].append(r)
assert len(raw)==2743 and len(blocks)==534 and set(old)==set(blocks)
lexer=SoundLexer(parse_tables(Path('literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs').read_text(encoding='utf8')))
records=[]
for key in sorted(blocks):
    assert time.perf_counter()-start<600
    r=prepare_block(blocks[key],lexer,old[key])
    if r['disposition']=='READY':
        r['source_only']=system.solve(r['words'],max_states=10000,max_edges=100000)
        r['actual']=system.solve(r['words'],r['target'],max_states=10000,max_edges=100000)
        r['negative_definition']=rotate_first_sound(r['target'],sounds)
        r['negative']=system.solve(r['words'],r['negative_definition']['target'],max_states=10000,max_edges=100000) if r['negative_definition']['status']=='DEFINED' else dict(status='NOT_DEFINED',count=None,witness=None)
    records.append(r)
savegz(out/'block_consistency.jsonl.gz',records)
counts=Counter();strata=defaultdict(Counter);paired=[];ready_changed=[]
for r in records:
    counts[r['disposition']]+=1;tag=r['quality_stratum']+'|'+r['source_layer_stratum'];strata[tag][r['disposition']]+=1
    if r['disposition']!='READY':continue
    strata[tag]['identity' if r['identity'] else 'changed']+=1
    for q in ['source_only','actual','negative']:
        strata[tag][q+'_'+r[q]['status']]+=1
        if r[q]['status']=='EXACT' and int(r[q]['count'])>0:strata[tag][q+'_compatible']+=1
    if not r['identity']:
        ready_changed.append(r)
        if all(r[q]['status']=='EXACT' for q in ['source_only','actual','negative']):paired.append(r)
actual_changed=sum(r['actual']['status']=='EXACT' and int(r['actual']['count'])>0 for r in ready_changed)
pa=sum(int(r['actual']['count'])>0 for r in paired);pn=sum(int(r['negative']['count'])>0 for r in paired)
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=test.testsRun,blocks=len(records),pairs=len(raw),disposition_blocks=dict(counts),strata={k:dict(v) for k,v in sorted(strata.items())},ready_changed_blocks=len(ready_changed),actual_compatible_changed=actual_changed,paired_exact_changed=len(paired),paired_actual_compatible=pa,paired_negative_compatible=pn,P1='PENDING_INDEPENDENT_AUDIT',P2='PASS' if actual_changed else 'FAIL' if ready_changed else 'NOT_EVALUABLE',P3='PASS' if pa>pn else 'FAIL' if paired else 'NOT_EVALUABLE',ground_truth_accuracy_claimed=False,source_QA_and_words_are_oracles=True,E731_gate_unchanged=True,seconds=time.perf_counter()-start)
dump(out/'summary.json',summary);assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864;print(summary)

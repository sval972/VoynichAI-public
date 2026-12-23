from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
import sys,time,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.source_sound_lexer import parse_tables,SoundLexer
from src.corpus.complete_block_readiness import assess_block
from tests.test_complete_block_readiness import TestCompleteBlockReadiness
reg=load('data/metadata/E731_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E731_code_freeze.json')['bindings'])
out=Path('results/E731/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter()
s=io.StringIO();test=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestCompleteBlockReadiness));dump(out/'scientific_tests.json',dict(tests=test.testsRun,all_complete=test.wasSuccessful(),output=s.getvalue()));assert test.wasSuccessful(),s.getvalue()
pairs=readgz('results/E723/v1/outer_token_pairs.jsonl.gz');assert len(pairs)==reg['expected_pairs'] and len({r['pair_id'] for r in pairs})==len(pairs)
blocks=defaultdict(list)
for r in pairs:
    assert r['role']=='PRIOR_TRAIN';blocks[r['case'],r['block_ordinal']].append(r)
assert len(blocks)==reg['expected_accepted_blocks']
table=Path('literature/raw/E729/8da2f90bee3ce1c07505fa432fc3729e3f7e02ea/vidyut-lipi/src/autogen_schemes.rs');lexer=SoundLexer(parse_tables(table.read_text(encoding='utf8')))
records=[]
for k in sorted(blocks):assert time.perf_counter()-start<600;records.append(assess_block(blocks[k],lexer))
savegz(out/'block_readiness.jsonl.gz',records)
counts=Counter(r['disposition'] for r in records);tokens=Counter()
for r in records:tokens[r['disposition']]+=r['parent_tokens']
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=test.testsRun,pairs=len(pairs),blocks=len(records),disposition_blocks=dict(sorted(counts.items())),disposition_parent_tokens=dict(sorted(tokens.items())),ready_groups=sorted({r['group_id'] for r in records if r['disposition'].startswith('READY_')}),ready_changed_blocks=counts['READY_CHANGED'],R1='PASS',R2='PASS' if counts['READY_CHANGED']>=1 else 'FAIL_NEXT_COMPATIBILITY_NOT_READY',rule_compatibility_run=False,new_corpus_or_protected_used=False,source_QA_and_boundaries_are_oracles=True,seconds=time.perf_counter()-start)
dump(out/'summary.json',summary);assert sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<67108864;print(summary)

from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.inverse_word_junction import InverseLexicon
from src.statistics.root_branching_diagnostic_v2 import root_rows,profile
from tests.test_root_branching_diagnostic_v2 import TestRootBranchingDiagnosticV2 as TestRootBranchingDiagnostic
verify_bindings(load('data/metadata/E736_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E736_code_freeze_v2.json')['bindings'])
out=Path('results/E736/v2');assert not out.exists();out.mkdir(parents=True)
s=io.StringIO();r=unittest.TextTestRunner(stream=s,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestRootBranchingDiagnostic));dump(out/'scientific_tests.json',dict(all_complete=r.wasSuccessful(),tests=r.testsRun,output=s.getvalue()));assert r.wasSuccessful()
cfg=load('data/processed/E735/search_input.json');g=readgz('results/E735/v1/unknown/graph.jsonl.gz')[0];truth=load('results/E735/v1/reference_truth.json');known=readgz('results/E735/v1/known/accepted_keys.jsonl.gz')[0]['witness']
model=InverseLexicon(cfg['words'],cfg['rules'],cfg['plaintext_alphabet']);assert len(model.records)<=200000 and model.receipt==g['compiler_receipt']
rows=root_rows(model.records,cfg['ciphertext'],cfg['plaintext_alphabet'],{e['record'] for e in g['edges'][0]},truth['reference_visible_key'],(known['words'][0],known['rule_ids'][0],known['emissions'][0]))
savegz(out/'root_records.jsonl.gz',rows);summary=profile(rows);c=summary['counts'];summary.update(utc=datetime.now(timezone.utc).isoformat(),P0='PENDING_INDEPENDENT_AUDIT',P1=c['distinct_child_states']>9999,P2=c['retained_reference_consistent_edges']>0,P3=c['retained_known_successful_first_edges']==0,known_first_edge_details=[{k:r[k] for k in ['ordinal','record','width','bound_labels','retained','outgoing_prefix']} for r in rows if r['known_successful_first_edge']],source_reference_is_posthoc_oracle=True,no_unknown_key_search=True)
dump(out/'summary.json',summary);dump(out/'compiler_receipt.json',model.receipt);assert sum(p.stat().st_size for p in out.iterdir())<10485760
print(summary)

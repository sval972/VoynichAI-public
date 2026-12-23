from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.frozen_key_pair import describe
from tests.test_frozen_key_pair import TestFrozenKeyPair
for name in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E751_'+name+'.json')['bindings'])
out=Path('results/E751/v1');assert not out.exists();out.mkdir(parents=True);stream=io.StringIO();t=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestFrozenKeyPair));dump(out/'scientific_tests.json',dict(all_complete=t.wasSuccessful(),tests=t.testsRun,output=stream.getvalue()));assert t.wasSuccessful()
cfg=load('data/processed/E749/search_input.json');ref=readgz('results/E749/v1/known/accepted_keys.jsonl.gz');candidate=readgz('results/E749/v1/unknown/accepted_key.jsonl.gz');assert len(ref)==len(candidate)==1
result=describe(cfg['ciphertext'],cfg['plaintext_alphabet'],ref[0],candidate[0],readgz('results/E743/v1/unit_profiles.jsonl.gz'));savegz(out/'pair_diagnostic.jsonl.gz',[result]);dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),fixtures=t.testsRun,**result['summary'],no_new_search_or_corpus=True));print(result['summary'])

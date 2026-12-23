from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,io,json,hashlib,os,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.grammar_relabeling import analyze_presentation
from tests.test_grammar_relabeling import TestGrammarRelabeling
reg=load('data/metadata/E743_preregistration.json')
for name in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E743_'+name+'.json')['bindings'])
out=Path('results/E743/v1');assert not out.exists();out.mkdir(parents=True);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestGrammarRelabeling));dump(out/'scientific_tests.json',dict(all_complete=r.wasSuccessful(),tests=r.testsRun,output=stream.getvalue()));assert r.wasSuccessful()
vocab=readgz('results/E734/v1/vocabulary_oracles.jsonl.gz')[0];cfg=load('results/E732/v1/compiled_inventory.json');assert vocab['scope']=='EXPOSED_TRAIN_TYPES_ORACLE' and len(vocab['words'])==2257 and len(cfg['rules'])==1468 and len(cfg['alphabet'])==52
inputs=dict(alphabet=cfg['alphabet'],words=vocab['words'],triples=[[r[k] for k in ('u','v','w')] for r in cfg['rules']]);dump(out/'presentation_input.json',inputs)
rolling=hashlib.sha256();count=0
with (out/'active_mapping_certificates.jsonl').open('xb') as certificates,(out/'checkpoint_journal.jsonl').open('xb') as journal:
    def certificate(index,mapping):
        global count
        line=(json.dumps(dict(candidate_index=index,mapping=list(mapping)),separators=(',',':'))+'\n').encode('utf8');certificates.write(line);rolling.update(line);count+=1
    def checkpoint(tested,n):
        certificates.flush();os.fsync(certificates.fileno());record=dict(utc=datetime.now(timezone.utc).isoformat(),tested=tested,certificates=n,certificate_prefix_bytes=certificates.tell(),certificate_prefix_sha256=rolling.hexdigest(),input_sha256=sha(out/'presentation_input.json'),code_freeze_sha256=sha('data/metadata/E743_code_freeze.json'));assert count==n
        journal.write((json.dumps(record,sort_keys=True)+'\n').encode('utf8'));journal.flush();os.fsync(journal.fileno());assert sum(p.stat().st_size for p in out.iterdir())<16777216
    result=analyze_presentation(**inputs,max_tested=reg['max_tested'],max_certificates=reg['max_certificates'],seconds_cap=reg['phase_seconds'],on_certificate=certificate,on_checkpoint=checkpoint)
savegz(out/'unit_profiles.jsonl.gz',result.pop('profiles'));savegz(out/'active_maps.jsonl.gz',[dict(mapping=m) for m in result.pop('active_maps')]);dump(out/'symmetry_result.json',result);assert count==result['summary']['stored_active_certificates'];assert sum(p.stat().st_size for p in out.iterdir())<16777216
print(result['summary'])

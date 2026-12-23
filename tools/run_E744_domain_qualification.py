from pathlib import Path
from datetime import datetime,timezone
import sys,unittest,io,time,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.relaxed_key_domains import RelaxedKeyDomains,complete_edge_filter
from src.statistics.unknown_key_junction import UnknownKeyJunction
from src.statistics.pruned_key_junction import PrunedKeyJunction
from tests.test_relaxed_key_domains import TestRelaxedKeyDomains,exact_keys
from tools.E744_cases import cases
for name in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E744_'+name+'.json')['bindings'])
out=Path('results/E744/v1');assert not out.exists();out.mkdir(parents=True);start=time.perf_counter();stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(TestRelaxedKeyDomains));dump(out/'scientific_tests.json',dict(all_complete=r.wasSuccessful(),tests=r.testsRun,output=stream.getvalue()));assert r.wasSuccessful()
rows=[]
for c in cases():
    model=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']);prop=model.propagate(c['ciphertext']);baseline=UnknownKeyJunction(c['words'],c['rules'],c['alphabet']).search(c['ciphertext']);filtered=PrunedKeyJunction(c['words'],c['rules'],c['alphabet']).search(c['ciphertext'],domains=prop['domains'],allowed_records=complete_edge_filter(prop))
    rows.append(dict(case=c,compiler_records=model.compiler.records,reference=exact_keys(c),propagation=prop,baseline=baseline,filtered=filtered))
savegz(out/'qualification_cases.jsonl.gz',rows);censors=[]
for cap,kwargs in [('CELL',dict(max_states=0)),('EDGE',dict(max_edges=0)),('PASS',dict(max_passes=0)),('TIME',dict(seconds_cap=0))]:
    c=cases()[1];model=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']);result=model.propagate(c['ciphertext'],**kwargs);assert result['status']=='CENSORED';censors.append(dict(cap=cap,kwargs=kwargs,case=c,result=result,edge_filter_is_none=complete_edge_filter(result) is None))
savegz(out/'intentional_censors.jsonl.gz',censors)
summary=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,fixtures=r.testsRun,registered_cases=len(rows),full_reference_keys=sum(len(row['reference']) for row in rows),P0='PENDING_INDEPENDENT_AUDIT',P1=any(any(len(d)<len(row['case']['alphabet']) for d in row['propagation']['domains']) for row in rows if row['propagation']['status']!='NO_KEY'),P2=rows[-1]['propagation']['status']=='FIXPOINT' and not rows[-1]['reference'],intentional_censors=len(censors),natural_or_native_inputs=False,no_new_cipher_benchmark=True,seconds=time.perf_counter()-start)
dump(out/'summary.json',summary);assert time.perf_counter()-start<60 and sum(p.stat().st_size for p in out.iterdir())<16777216;print(summary)

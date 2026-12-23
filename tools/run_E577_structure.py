from pathlib import Path
import sys,time,unicodedata,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E468_unit_views import groups
from src.statistics.known_word_structure import structure
p=load('data/metadata/E577_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E577/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_known_word_structure'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==10
source=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];rows=[]
for i,w in enumerate(source):
    unit=groups(w,'BASE_MARK');rows.append(dict(index=i,literal_word=w,units=unit,letter_leading=all(unicodedata.category(u[0]).startswith('L') for u in unit)))
dump(out/'literal_training_rows.json',rows);started=time.monotonic();records=[];candidate=None
for maximum in p['max_unit_lengths']:
    if time.monotonic()-started>=p['max_seconds']:break
    r=structure(rows,maximum,source[p['seed_index']],p['target_words'],p['active_cap']);dump(out/('max_'+str(maximum)+'.json'),r);records.append(dict(max_units=maximum,eligible_type_count=len(r['eligible_rows']),component_count=len(r['components']),seed_component_words=len(r['seed_component']['word_indices']),selected_count=len(r['selected_rows']),selected_indices=[s['index'] for s in r['selected_rows']],active_units=len(r['active_units']),status=r['selection_status'],reason=r['refusal_reason']))
    if candidate is None and r['selection_status']=='READY':candidate=dict(max_units=maximum,selected_rows=r['selected_rows'],active_units=r['active_units'],source_selection_only_not_inference=True)
    dump(out/'progress.json',dict(completed=len(records),records=records,seconds=time.monotonic()-started));print(records[-1],flush=True)
dump(out/'prospective_candidate.json',dict(status='READY' if candidate is not None else 'NO_CANDIDATE',candidate=candidate));dump(out/'summary.json',dict(status='COMPLETE' if len(records)==5 else 'CENSORED',records=records,unicode_version=unicodedata.unidata_version,seconds=time.monotonic()-started,no_inference_or_new_text=True))

from pathlib import Path
import sys,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E352_label_policy import readiness
reg=load('data/metadata/E352_stageB_registration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
# Load this exact test class; importing E351 fixture helpers must not recount its suite.
from tests.test_E352_label_policy import Policy
suite=unittest.defaultTestLoader.loadTestsFromTestCase(Policy); tested=unittest.TextTestRunner(verbosity=1).run(suite); assert tested.wasSuccessful() and tested.testsRun==12
O=Path('results/E352/v1'); assert not O.exists(); O.mkdir(parents=True)
dump(O/'fixtures.json',dict(tests=tested.testsRun,failures=len(tested.failures),errors=len(tested.errors)))
rows=load('results/E351/v1/selected_page_line_ledger.json'); old=load('results/E351/v1/paired_label_ledger.json'); lookup={(r['source_id'],r['locus_id']):r for r in rows}; assert len(lookup)==len(rows)
pairs=[]
for p in old:
    z=lookup[('ZL',p['locus_id'])]; i=lookup[('IT',p['locus_id'])]; zr=readiness(z); ir=readiness(i)
    both=zr['plain'] and ir['plain']; single=zr['single_token'] and ir['single_token']; equal=z['text_without_comments']==i['text_without_comments']
    category='plain_equal' if both and equal else ('plain_disagree' if both else 'not_both_plain')
    pairs.append(dict(locus_id=p['locus_id'],page=p['page'],physical_group=p['physical_group'],ZL_raw_text=z['raw_text'],IT_raw_text=i['raw_text'],ZL_literal=z['text_without_comments'],IT_literal=i['text_without_comments'],ZL_readiness=zr,IT_readiness=ir,both_plain=both,both_single=single,plain_equal=both and equal,literal_equal=equal,category=category,E351_original_both_clear_single=p['both_clear_single'],E351_original_clear_equal=p['clear_equal']))
n=len(pairs); assert n==reg['denominator']
totals={k:sum(p[k] for p in pairs) for k in ('both_plain','both_single','plain_equal')}
gates={g:('PASS' if totals[k]*d>=n*a else 'FAIL') for g,k,(a,d) in (('B1','both_plain',reg['B1_minimum']),('B2','plain_equal',reg['B2_minimum']),('B3','both_single',reg['B3_minimum']))}
pages={page:dict(labels=sum(p['page']==page for p in pairs),**{k:sum(p['page']==page and p[k] for p in pairs) for k in totals}) for page in sorted({p['page'] for p in pairs})}
dump(O/'paired_label_ledger.json',pairs); dump(O/'summary.json',dict(labels=n,physical_groups=['f71','f72'],pages=pages,**totals,categories=dict(collections.Counter(p['category'] for p in pairs)),gates=gates,E351_original_zero_preserved=True,outcome_informed_correction=True,not_physical_reading_or_names=True))
print(dict(labels=n,**totals,gates=gates))

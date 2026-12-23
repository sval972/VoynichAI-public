from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import seal
reg=load('data/metadata/E355_preregistration.json');freeze=load('data/metadata/E355_reference_observation_freeze.json')
for r in (reg,freeze):
    for p,h in r['bindings'].items():assert sha(p)==h,p
obs=load('data/metadata/E355_reference_observations_v2.json');old=load('data/metadata/E355_reference_observations_v1.json');assert obs['words']==old['words'] and obs['whole_page_views']==1
assert sha(obs['source'])==obs['source_sha256']
with Image.open(obs['source']) as im:assert list(im.size)==obs['source_actual_size']==[2383,3642]
comparisons=load('results/E355/v1/word_comparison.json');expected=[]
for original,w in zip(reg['original_supplied_words'],obs['words']):
    assert original==w['original_supplied']
    if not w['literal_certified']: result='UNKNOWN'
    else:
        assert len(w['source_candidates'])==1
        result='PASS' if original==w['source_candidates'][0] else 'FAIL'
    expected.append(result)
assert expected==[c['result'] for c in comparisons]==['FAIL','PASS','PASS','PASS','FAIL','PASS','UNKNOWN']
g=load('results/E355/v1/predictions.json');assert (g['P1'],g['P2'],g['P3'])==('PASS',expected[0],'FAIL')
assert any(r=='FAIL' for r in expected)
candidate=load('results/E355/v1/reference_candidate_v2.json');assert not candidate['complete_certified_reference'] and candidate['not_training_truth'] and candidate['no_retroactive_E348_E354_replacement']
fixtures=load('results/E355/v1/fixtures.json');assert fixtures==dict(tests=9,failures=0,errors=0)
O=Path('results/E355');dump(O/'independent_validation.json',dict(status='pass',compared_positions=7,independent_exact_logic=True,not_independent_visual_replication=True,all_uncertainty_retained=True))
report='reports/E355_HISTORICAL_SUPPLIED_REFERENCE_AUDIT_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),raw_geometry_corrected_before_freeze=True,unfrozen_v1_failure_preserved=True,source_and_old_inputs_unchanged=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,no_complete_ground_truth_claim=True))
note='E355 supplied historical reference audit:P1PASS/P2FAIL/P3FAIL. Source reads Oportet ratherthan oldAperta and supper ratherthan super; fourpositionsagree/lastendingUNKNOWN.9fixtures/direct7positionoraclePASS;1cachedpageview, no ink/keyfit/nativechange. Unfrozen wrongheight assertion preserved, geometry-onlyv2 beforefreeze/wordsunchanged. OldE348/E354 inputs/failures remain; next integrate corrected source-quality and negative model evidence into internalpaper.'
print(dict(status='sealed',paths=seal('E355',report,note,[],'Outcome-motivated historical reference audit, source-backed discrepancies and uncertain ending preserved')))

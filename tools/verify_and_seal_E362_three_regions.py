from pathlib import Path
import sys
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E362_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E362_TRAIN_crop_preparation_v1');old=load('data/metadata/E353_preregistration.json');assert reg['selected_pair']==old['selected_pair'] and reg['original_witness_records']==old['original_witness_records'] and reg['split']=='train'
records=load('results/E362/inspection/crop_receipts.json');assert len(records)==3
for d,r in zip(records,reg['regions']):
    assert d['region']==r and d['source_sha256']==sha(r['source']) and d['crop_sha256']==sha(d['crop'])
    with Image.open(r['source']) as full,Image.open(d['crop']) as saved:
        with full.crop(r['box']).convert('RGB') as crop:assert crop.size==saved.size and ImageChops.difference(crop,saved).getbbox() is None
p='data/metadata/E362_physical_observations_v1.json';obs=load(p);assert load('data/metadata/E362_physical_observation_freeze.json')['observation_sha256']==sha(p)
assert obs['view_budget_closed'] and obs['views']==dict(candidate_1=1,candidate_2=1,candidate_3=1) and obs['same_observer_primed']
assert [c['candidate_id'] for c in obs['regions']]==[r['id'] for r in reg['regions']]
allowed=('PASS','FAIL','UNKNOWN');assert all(obs[k] in allowed for k in ('literal_correspondence_status','unique_span_among_views_status','depicted_element_binding_status'))
gates=dict(G1='PASS',G2=obs['literal_correspondence_status'],G3=obs['unique_span_among_views_status'],G4=obs['depicted_element_binding_status'])
if gates['G2']!='PASS':assert gates['G3']!='PASS'
assert obs['no_unrelated_native_strings_transcribed'] and obs['no_semantic_or_language_assignment'] and obs['no_protected_text_exposure']
dump(Path('results/E362/readiness_gates.json'),gates)
report='reports/E362_TRAIN_THREE_REGION_LABEL_DETAIL_REPORT.md';text=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E362/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),exact_crop_and_source_pixels_verified=True,three_view_budget_closed=True,TRAIN_exposed_group_only=True,overlap_not_independent_evidence=True,not_independent_paleography=True,old_results_unchanged=True))
dump(Path('results/E362/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
note=f'E362 all three fixed E353 TRAIN label crops inspected once: {gates}. Exact source/crops/witnesses/budget audited; raw-coordinate overlap retained, same primed observer not independent confirmation. No unrelated transcription or semantics, no protected corpus, guard clean. Native physical readiness remains distinct from a name/translation.'
print(dict(status='sealed',paths=seal('E362',report,note,[],'Fixed-detail TRAIN label comparison retaining location and semantic uncertainty')))

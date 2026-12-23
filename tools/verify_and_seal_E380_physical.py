from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E380_preregistration.json');verify_bindings(reg['bindings']);check_guard('E380_known_botanical_acquisition_v1')
r=load('results/E380/acquisition_receipt.json');f=load('data/metadata/E380_observation_freeze.json');verify_bindings(f['bindings'])
obs=load('data/metadata/E380_physical_observations_v1.json');assert sha('data/metadata/E380_physical_observations_v1.json')==f['observation_sha256']
assert r['success'] and r['status']==200 and r['image_requests']==1 and r['requested_url']==reg['advertised_url'] and r['actual_size']==[398,600] and r['bytes']==324465 and sha(r['path'])==r['sha256']
assert obs['whole_views']==1 and obs['detail_views']==2 and obs['budget_closed'] and obs['intrinsic_physical_unit_counts']==[None,None]
assert obs['final_predictions']==dict(K1='PENDING_RETENTION',K2='UNKNOWN',K3='PASS',K4='UNKNOWN')
region=load('data/metadata/E380_detail_region_freeze.json');verify_bindings(region['bindings']);crops=load('results/E380/inspection/crop_receipts.json')
with Image.open(r['path']) as im:
    raw=im.convert('RGB')
    for c,d in zip(crops,region['details']):
        assert c['entry']==d['entry'] and c['box']==d['box'] and c['no_resize_rotation_or_enhancement']
        assert sha(c['path'])==c['sha256']
        with Image.open(c['path']) as detail:
            assert list(detail.size)==c['size'] and detail.tobytes()==raw.crop(d['box']).tobytes()
R=Path('results/E380/v1');assert not R.exists();R.mkdir()
dump(R/'retention_validation.json',dict(status='pass',final_predictions=dict(K1='PASS',K2='UNKNOWN',K3='PASS',K4='UNKNOWN'),raw_and_both_detail_pixels_exact=True,same_source_not_independent_reading=True,known_control_not_ready_for_full_ink_transcription=True,no_native_comparison_or_dictionary_change=True))
report='reports/E380_KNOWN_MEDIEVAL_BOTANICAL_PHYSICAL_REPORT.md';assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings={**reg['bindings'],**f['bindings'],'data/metadata/E380_preregistration.json':sha('data/metadata/E380_preregistration.json'),'data/metadata/E380_observation_freeze.json':sha('data/metadata/E380_observation_freeze.json'),'data/metadata/E380_physical_observations_v1.json':f['observation_sha256']}
note='E380 known M.873fol1r physical control:K1/K3PASS,K2/K4UNKNOWN. Advertised398x600 derivative/1whole2fixed details/clean guard; distinct caption contexts supported, first complete supplied inscription/abbreviation unresolved. No intrinsic units/taxon/native comparison; not ready fullword benchmark. Next separate first-advertised additional asset qualification.'
print(dict(status='sealed',paths=seal('E380',report,note,[r['path']],'Known medieval botanical guided caption locations with small-derivative reading uncertainty',bindings)))

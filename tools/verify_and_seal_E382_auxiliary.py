from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
reg=load('data/metadata/E382_preregistration.json');verify_bindings(reg['bindings']);f=load('data/metadata/E382_observation_freeze.json');verify_bindings(f['bindings'])
p='data/metadata/E382_physical_observations_v1.json';assert sha(p)==f['observation_sha256'];obs=load(p)
assert obs['whole_views']==1 and obs['detail_views']==0 and obs['budget_closed'] and obs['no_detail_generated']
assert not obs['first_supplied_prefix_group_present'] and obs['first_supplied_terminal_group_visible'] and not obs['complete_first_inscription_coverage']
assert obs['final_predictions']==dict(C1='PASS',C2='FAIL',C3='NOT_READY')
assert sha(reg['source_asset'])==sha(reg['inspection_copy']) and Path(reg['source_asset']).read_bytes()==Path(reg['inspection_copy']).read_bytes()
with Image.open(reg['inspection_copy']) as im:assert list(im.size)==reg['source_size']==[374,600]
assert sorted(p.name for p in Path('results/E382/inspection').iterdir())==['byte_copy_receipt.json','first_auxiliary_byte_copy.jpg']
R=Path('results/E382/v1');assert not R.exists();R.mkdir()
dump(R/'retention_validation.json',dict(status='pass',final_predictions=obs['final_predictions'],byte_copy_and_observation_freezes_exact=True,whole_views=1,details=0,requests=0,fixed_target_clipped_no_target_switch=True,no_native_or_independent_reading_claim=True))
report='reports/E382_KNOWN_AUXILIARY_LABEL_CONTENT_REPORT.md';assert all('**'+x+'.**' in Path(report).read_text(encoding='utf8') for x in ('Question','Approach','Findings','Limitations','Next step'))
bindings={**reg['bindings'],**f['bindings'],p:f['observation_sha256'],'data/metadata/E382_observation_freeze.json':sha('data/metadata/E382_observation_freeze.json')}
note='E382 first auxiliary content:C1PASS,C2FAIL,C3NOT_READY. Existing374x600scene detail corresponds to parent folio but clips fixed first-caption prefix/abbreviation;1whole0details0requests,no target switch. E380UNKNOWN/E381sizeFAIL unchanged. Close bounded auxiliary route; synthesize qualified/failed methods and independently justified next reader.'
print(dict(status='sealed',paths=seal('E382',report,note,[],'Knownfolio auxiliary content with clipped fixed inscription, no target switch',bindings)))

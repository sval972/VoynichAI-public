from pathlib import Path
import sys
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E360_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E360_physical_crop_preparation_v1')
rec=load('results/E360/inspection/crop_receipts.json');assert len(rec)==2
for d,r in zip(rec,reg['regions']):
    assert d['region']==r and d['source_sha256']==sha(r['source']) and d['crop_sha256']==sha(d['crop'])
    with Image.open(r['source']) as full,Image.open(d['crop']) as saved:
        with full.crop(r['box']).convert('RGB') as crop:assert crop.size==saved.size and ImageChops.difference(crop,saved).getbbox() is None
obsfile='data/metadata/E360_physical_observations_v1.json';f=load('data/metadata/E360_physical_observation_freeze.json');assert f['observation_sha256']==sha(obsfile)
obs=load(obsfile);assert obs['views']==dict(first_word=1,printed_key=1) and obs['view_budget_closed'] and obs['same_observer_primed'] and obs['supplied_reference']=='Oportet'
assert type(obs['complete_physical_partition_certified']) is bool
if obs['complete_physical_partition_certified']:
    n=obs['certified_unit_count'];labels=obs['supported_key_labels_in_physical_order']
    assert type(n) is int and n>0 and len(labels)==n and all(isinstance(v,list) for v in labels)
    compatible=n==len(reg['supplied_reference']) and all(c in labels[i] for i,c in enumerate(reg['supplied_reference']))
    gates=dict(G1='PASS',G2='PASS',G3='PASS' if compatible else 'FAIL')
else:
    assert obs['certified_unit_count'] is None
    gates=dict(G1='PASS',G2='UNKNOWN',G3='NOT_RUN')
dump(Path('results/E360/predictions.json'),gates)
report='reports/E360_FIRST_HISTORICAL_WORD_PHYSICAL_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E360/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),exact_crop_pixels_verified=True,two_view_budget_closed=True,not_independent_paleography=True,all_old_outcomes_unchanged=True))
dump(Path('results/E360/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
note=f'E360 mechanical first-word/key two-region inspection: {gates}; exact source/crop retention and view budget audited. Primed supplied Oportet reference not blind truth; all marks and alternatives retained. No new source/native data, guard clean; next source-specific historical key/abbreviation constraints, no tuned units.'
print(dict(status='sealed',paths=seal('E360',report,note,[],'Bounded first-word physical inventory preserving uncertain marks and priming')))

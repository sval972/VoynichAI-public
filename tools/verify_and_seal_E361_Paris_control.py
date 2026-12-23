from pathlib import Path
import sys
from PIL import Image,ImageChops
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal
reg=load('data/metadata/E361_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E361_Paris_crop_preparation_v1')
rec=load('results/E361/inspection/crop_receipts.json');assert len(rec)==2
for d,r in zip(rec,reg['regions']):
    assert d['region']==r and d['source_sha256']==sha(r['source']) and d['crop_sha256']==sha(d['crop'])
    with Image.open(r['source']) as full,Image.open(d['crop']) as saved:
        with full.crop(r['box']).convert('RGB') as crop:assert crop.size==saved.size and ImageChops.difference(crop,saved).getbbox() is None
p='data/metadata/E361_physical_observations_v1.json';obs=load(p);f=load('data/metadata/E361_physical_observation_freeze.json');assert f['observation_sha256']==sha(p)
assert obs['views']==dict(plate_first_line=1,printed_excerpt=1) and obs['view_budget_closed'] and obs['already_exposed_primed_control']
ready=obs['complete_first_word_partition_supported'] and obs['unique_excerpt_binding_supported']
if ready:
    assert type(obs['certified_unit_count']) is int and obs['certified_unit_count']==len(obs['physical_units'])
    labels=[u['supported_fixed_key_labels'] for u in obs['physical_units']];word=reg['supplied_first_word'];compatible=len(labels)==len(word) and all(c in labels[i] for i,c in enumerate(word))
    gates=dict(G1='PASS',G2='PASS',G3='PASS' if compatible else 'FAIL')
else:
    assert obs['certified_unit_count'] is None;gates=dict(G1='PASS',G2='UNKNOWN',G3='NOT_RUN')
dump(Path('results/E361/predictions.json'),gates)
report='reports/E361_PARIS_SUPPLIED_KEY_FIRST_WORD_CONTROL_REPORT.md';t=Path(report).read_text(encoding='utf-8');assert all('**'+p+'.**' in t for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks();dump(Path('results/E361/retention_validation.json'),dict(status='pass',prior_unique_E_hash_checks=len(prior),exact_source_crops_verified=True,closed_two_view_budget=True,not_independent_paleography_or_blind_decoding=True,old_failures_preserved=True))
dump(Path('results/E361/report_validation.json'),dict(status='pass',report_sha256=sha(report),plain_language_complete=True))
note=f'E361 mechanically selected Paris supplied-key control: {gates}. Physical/source limitations retained; exact crops and two-view budget audited, primed example not blind key recovery or native reading. No new sources/native features, guard clean; next separately registered TRAIN physical label-region pilot.'
print(dict(status='sealed',paths=seal('E361',report,note,[],'Supplied-key Paris first-word compatibility control preserving physical uncertainty')))

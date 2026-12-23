from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
src=Path('tools/run_E374_template_shapes.py');audit=Path('tools/verify_E374_template_shapes.py')
out=Path('tools/run_E385_all_owned_shapes.py');aout=Path('tools/verify_E385_all_owned_shapes.py');assert not out.exists() and not aout.exists()
s=src.read_text(encoding='utf8').replace('E374','E385')
old='from tools.E385_template_shapes import normalize,replicate,scores,decide,extract_templates'
new='from tools.E374_template_shapes import normalize,replicate,scores,decide\nfrom tools.E385_all_owned_shapes import extract_templates,source_ledger'
assert old in s;s=s.replace(old,new)
old="suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_E385_template_shapes')"
new="suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(n) for n in ('tests.test_E374_template_shapes','tests.test_E385_all_owned_shapes')])"
assert old in s;s=s.replace(old,new)
needle="raw={t:extract_templates(load(f'results/E358/v1/ownership_t{t}_c8.json'),reg['cells']) for t in [130,100,160]};labels="
replacement="dump(R/'source_pixel_ledgers.json',{str(t):source_ledger(load(f'results/E358/v1/ownership_t{t}_c8.json'),reg['cells']) for t in (130,100,160)})\n"+needle
assert needle in s;s=s.replace(needle,replacement);out.write_text(s,encoding='utf8')
s=audit.read_text(encoding='utf8').replace('E374','E385')
s=s.replace("dict(tests=12,failures=0,errors=0)","dict(tests=20,failures=0,errors=0)")
old="        d[cell['id'][4:]]=[(p%width,p//width) for p in c['pixels']]"
new="        owned=[e['component'] for e in rec['all_global_components'] if e['owner']==i];pixels=sorted(p for part in owned for p in part['pixels']);assert len(pixels)==len(set(pixels));d[cell['id'][4:]]=[(p%width,p//width) for p in pixels]"
assert old in s;s=s.replace(old,new)
needle='\ndef oracle(points,g):'
extra="""
# Full ownership/uncertainty ledger independently replayed; old-major mask is a strict subset or equal.
ledgers=load('results/E385/v1/source_pixel_ledgers.json');membership_checks=[]
for threshold in (130,100,160):
    rec=load(f'results/E358/v1/ownership_t{threshold}_c8.json');ledger=ledgers[str(threshold)];width,height=rec['band_size'];globalpixels=[p for e in rec['all_global_components'] for p in e['component']['pixels']]
    assert len(globalpixels)==len(set(globalpixels)) and ledger['all_foreground_pixels']==sorted(globalpixels) and ledger['band_size']==[width,height]
    unknown=[dict(source_list_index=j,original_component_index=e.get('component_index'),area=e['component']['area'],pixels=e['component']['pixels']) for j,e in enumerate(rec['all_global_components']) if e['owner'] is None]
    assert unknown==ledger['unknown_owner_components'] and ledger['all_small_owned_components_retained']
    for i,(cell,item) in enumerate(zip(reg['cells'],ledger['entries'])):
        components=[dict(source_list_index=j,original_component_index=e.get('component_index'),area=e['component']['area'],pixels=e['component']['pixels']) for j,e in enumerate(rec['all_global_components']) if e['owner']==i]
        pixels=sorted(p for comp in components for p in comp['pixels']);major=next(comp for comp in components if comp['area']>=12);small=[comp for comp in components if comp['area']<12]
        assert item==dict(label=cell['id'][4:],components=components,pixels=pixels,major_component_indices=[major['source_list_index']],small_component_indices=[comp['source_list_index'] for comp in small],small_pixels=sum(comp['area'] for comp in small))
        assert set(major['pixels'])<=set(pixels)
        membership_checks.append(dict(threshold=threshold,label=item['label'],old_major_pixels=len(major['pixels']),all_owned_pixels=len(pixels),added_same_owner_small_pixels=item['small_pixels']))
assert len(membership_checks)==69
dump(Path('results/E385/v1/all_pixel_membership_checks.json'),membership_checks)
"""
assert needle in s;s=s.replace(needle,'\n'+extra+needle);aout.write_text(s,encoding='utf8')
p=Path('data/metadata/E385_code_adapter_freeze.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in [src.as_posix(),audit.as_posix(),out.as_posix(),aout.as_posix(),'tools/prepare_E385_policy_code.py']},only_mask_union_and_pixel_ledger_and_new_fixtures_changed=True,old_normalizer_scorer_decider_and_readiness_thresholds_unchanged=True,old_sources_and_original_producer_auditor_unchanged=True))
print('E385 all-owned-mask-only producer/auditor adaptation frozen before source scoring')

"""Independent gate/preservation audit; no claim to certify observer handwriting."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
for name in ['E752_preregistration.json','E752_code_freeze.json','E752_visual_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
obs=load('results/E752/v1/visual_observations.json')
assert len(obs['views'])==2
assert [r['printed_page'] for r in obs['views']]==['383','384']
for r in obs['views']:
    with Image.open(root/r['path']) as im:assert list(im.size)==r['original_pixels']
    assert r['views']==1 and r['detail_requested']=='original'
    assert r['tool_display_pixels']!=r['original_pixels']
groups=obs['comparison_groups'];assert [g['id'] for g in groups]==['Greek_A','Greek_B','Roman_CNT_endings']
assert [len(g['rows']) for g in groups]==[6,6,5]
assert all([r['row'] for r in g['rows']]==list(range(1,len(g['rows'])+1)) for g in groups)
roman=groups[2]
assert [r['literal_reading'] for r in roman['rows']]==['cla','cra','cima','cina','clac']
assert all(r['reading_status']=='clear_at_supplied_view' for r in roman['rows'])
assert len({r['modifier'] for r in roman['rows']})==5
assert all(r['modifier'].startswith('dot_') for r in roman['rows'][:4])
assert roman['rows'][4]['modifier']=='crossing_lower_stroke_no_detached_dot'
assert 'ending' in roman['role'] and 'rather than word' in roman['source_warning']
assert obs['no_extra_crop_zoom_or_enhancement']
assert any('No word-to-principal' in x for x in obs['scope_limits'])
assert all('provisional' in r['reading_status'] or 'uncertain' in r['reading_status'] for g in groups[:2] for r in g['rows'])
for tag in ['E752_acquire_v1','E752_render_v1','E752_render_audit_v1']:
    g=load(f'logs/storage_resume_2026_10_03/{tag}_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',
           P1='PASS_SINGLE_OBSERVER_PRINTED_POSITIONAL_CONTROL',P2='NOT_READY',
           original_pdf_bytes=1014880,pagecount=19,printed_pages=[383,384],
           observations=17,roman_ending_rows=5,Greek_comparison_rows=12,view_count=2,
           grouped_readings_and_gate_checked=True,all_scoped_binding_hashes_verified=True,
           observer_readings_not_independently_paleographically_certified=True,
           no_native_inference_or_full_word_relation=True,producer_imports=False,
           transport_resizing_disclosed=True,external_peer_review=False)
with (root/'results/E752/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
print(json.dumps(audit,indent=2))

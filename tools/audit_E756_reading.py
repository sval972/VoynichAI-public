"""Frozen source/coverage/readiness audit; no producer imports or new views.

Checks records and separately received citation, not Fraktur transcription truth.
"""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
checked={}
for name in ['E756_preregistration.json','E756_code_freeze.json','E756_visual_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p;checked[p]=h
obs=load('results/E756/v1/visual_observations.json');render=load('results/E756/v1/render_freeze.json')
assert obs['source_sha256']==render['source_sha256']==hashlib.sha256((root/'data/raw/external_methods/E755/source_entity.bin').read_bytes()).hexdigest()
assert [v['pdf_page'] for v in obs['views']]==list(range(3,12))
assert len(obs['views'])==9 and sum(v['views'] for v in obs['views'])==9
assert set(render['files'])=={v['path'] for v in obs['views']}
for v in obs['views']:
    assert hashlib.sha256((root/v['path']).read_bytes()).hexdigest()==render['files'][v['path']]['sha256']
    with Image.open(root/v['path']) as im:assert im.size==(1682,1189)
assert [(v['printed_left'],v['printed_right']) for v in obs['views'][1:]]==[(str(i),str(i+1)) for i in range(2,17,2)]
assert obs['views'][0]['printed_right']=='1'
assert obs['coverage']['section4_printed_pages']==[12,13,14,15,16]
assert obs['coverage']['complete_spreads_visible'] and obs['coverage']['prose_readable']
assert obs['coverage']['printed_PDF_mapping_verified'] and not obs['coverage']['all_diagram_signs_transcribed']
claims=obs['observations'];assert [o['id'] for o in claims]==[f'O{i:02d}' for i in range(1,26)]
assert all(o['pdf_page'] in range(3,12) and o['printed_page'] and o['locator'] and o['layer'] and o['paraphrase'] for o in claims)
assert claims[3]['layer']=='author explicit uncertainty' and claims[7]['layer']=='author explicit conjecture'
components=obs['rule_readiness_components']
assert components['older_system_whole_word_examples_present'] and components['example_labels']==['amo','amas','amat']
required=['complete_principal_auxiliary_unit_inventory','all_case_declension_and_eight_position_assignments_explicit','full_example_derivations_supplied']
rule_ready=all(components[k] for k in required)
assert not rule_ready and not components['younger_inventory_complete']
assert components['critical_edition_named'] and not components['critical_edition_read']
assert not components['primary_witness_shelfmarks_established_here']
prior=load('literature/notes/LR115/02_primary_sources.json')['result']
assert 'Zwei Stenographiesysteme' in prior and '1912' in prior
assert 'Mentz, Zwei Stenographiesysteme' in claims[21]['literal']
assert 'zweifelhaft' in claims[15]['literal']
exposure=load('data/metadata/E756_exposure_log.json')
assert exposure['PDF_pages_viewed_once']==list(range(3,12))
assert exposure['printed_body_pages_exposed']==list(range(1,18)) and exposure['adjacent_modern_page17_exposed']
assert exposure['native_DCS_CATMuS_body_reads']==exposure['network_GETs_OCR_crops_text_extraction']==0
assert not exposure['future_pristine_evaluation_claimed']
guard=load('logs/storage_resume_2026_10_03/E756_render_v1_guard.json')
assert guard['worker_returncode']==0 and guard['stop_reason'] is None and not guard['storage_events']
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1='PASS_SCOPE_ONLY',
       P2='NOT_READY_INCOMPLETE_OR_UNCERTIFIED_OPERATIONAL_MAPPING',
       P2_positive_components='Conceptual composition, partial tables and three older-system labelled word notes present',
       P3='PASS_IDENTIFIED_EDITION_REFERENCE_ONLY_NOT_READ',P4='NOT_READY',
       views=9,observations=25,checked_bindings=len(checked),producer_imports=False,scope_closed=True,
       citation_dependence='Johnen and Haines both cite Mentz; not two independent rule observations',
       no_native_or_protected_body=True,external_peer_review=False,
       limits='Verifies frozen records, hashes, coverage, recorded omissions and citation lineage; cannot independently certify visual German/sign readings or source truth')
with (root/'results/E756/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r,ensure_ascii=False))

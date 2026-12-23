from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E543_preregistration.json');verify_bindings(p['bindings']);check_guard('E543_FIXED_TRAIN_CENTRAL_ROLE_CONTEXTS');prepared=load('results/E543/v1/prepared_contexts.json')
ordinary_boxes=[[1200,1860,1375,1940],[1295,1540,1410,1608],[3075,1480,3180,1570],[5025,1455,5155,1515],[6890,1540,7050,1605]]
ring_boxes=[[920,1400,1660,2160],[1080,1150,1740,1750],[2935,1110,3515,1710],[4835,1140,5400,1720],[6760,1235,7260,1715]]
descriptions=[
'One darker short horizontal writing group below the central body, visibly separated from the lighter curved text path. Angular/connected letter-like shapes differ from repeated loop/raised-stroke forms around the perimeter. No characters read.',
'One compact darker horizontal note low inside the central depiction area; surrounding lighter text follows a near-circular path and differs in ductus. The central animal and plant-like patch remain possible competing referents.',
'One darker compact note below the central body, distinct from lighter curved text. A hole at far left reveals an unresolved underlay; no letters or page ownership from that underlay are interpreted.',
'One darker short horizontal note low between the two central human depictions, distinct from lighter perimeter writing. It could concern the pair, one member or the diagram; exclusive ownership is not established.',
'One darker short note below the lower of two stacked central depictions; some thin drawn strokes lie nearby/overlap. Lighter text runs around the compartment. Exact characters, complete segmentation and referent remain unverified.'
]
contexts=[];events=[]
for i,(view,r) in enumerate(zip(p['views'],prepared)):
    box=view['frozen_context_box']
    for approximate in [ordinary_boxes[i],ring_boxes[i]]:assert box[0]<=approximate[0]<approximate[2]<=box[2] and box[1]<=approximate[1]<approximate[3]<=box[3]
    groups=[dict(group=1,style='ORDINARY_SCRIPT_LIKE',extent='COMPLETE_VISIBLE',source_box_approximate=ordinary_boxes[i],inside_central_compartment=True,detached_group=True,other_depiction_competing=True,placement='Short low central note, separate from curved perimeter writing',observation=descriptions[i],not_segmentation_or_hand_truth=True),dict(group=2,style='MAIN_SCRIPT_LIKE',extent='PARTIAL_OR_UNKNOWN',source_box_approximate=ring_boxes[i],inside_central_compartment=False,detached_group=False,other_depiction_competing=True,placement='Curved text on compartment perimeter with nearby outer figures/stars',observation='Repeated loop/raised-stroke forms follow a curved path; no unique text beginning/end or complete token reading certified. Bounding rectangle surrounds the path and is not an ink mask.',not_segmentation_or_hand_truth=True)]
    contexts.append(dict(identity=view['identity'],writing_groups=groups,inventory_complete=True,central_compartment_coverage_adequate=True,coverage_scope='Prominent central writing and the surrounding perimeter path visible; no inventory of all peripheral captions or hidden/ghost layers',central_native_caption='NONE_CERTIFIED_WITHIN_FIXED_CONTEXT',uncertainties=['Styles are one primed nonexpert judgment, not a dated hand or language classification','No character sequence, word identity or month/sign name inferred','Proximity does not establish whether a note refers to depiction, composite, period or diagram','Central visual extent does not certify atomic glyph boundaries or text completeness'],view_count=1))
    events.append(dict(identity=view['identity'],image_path=view['image_path'],image_sha256=sha(view['image_path']),requested_detail='original',artifact_dimensions=r['size'],UI_scaling_not_independently_measured=True,manual_views=1,covered_original_TRAIN_groups=view['covered_TRAIN_groups'],already_exposed_discovery_not_fresh_confirmation=True,no_dictionary_or_character_transcription=True))
obs=Path('data/metadata/E543_central_roles_observations.json');exposure=Path('data/metadata/E543_native_exposure_record.json');assert not obs.exists() and not exposure.exists()
dump(obs,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),observer='root; one primed nonexpert, no independent paleographic validation',contexts=contexts,semantic_or_dating_assignments=False,source_word_readings_not_recorded=True,prior_E350_taxonomy_failures_unchanged=True))
dump(exposure,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),views=events,total_new_manual_views=5,new_source_requests=0,images_reused_from_E350=True,protected_page_not_requested=True,uncertain_underlay_repeated_exposure=dict(context=events[2]['identity'],location='hole at left outside central caption',ownership='UNKNOWN; already noted in E350',transcribed_or_used_in_features=False),no_new_native_text_extraction_or_language_model=True))
target=Path('data/metadata/E543_observation_freeze_v1.json');assert not target.exists();paths=[obs,exposure,Path('tools/record_and_freeze_E543_observations.py')]+[s for s in Path('results/E543/v1').rglob('*') if s.is_file()]
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_gate_grading=True,observation_script_written_after_views_not_retroactively_preregistered=True,bindings={s.as_posix():sha(s) for s in paths}))

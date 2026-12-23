from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E550_preregistration.json');verify_bindings(p['bindings']);check_guard('E550_FIXED_FIFTEEN_TRAIN_CONTACT_SHEETS');prepared=load('results/E550/v1/prepared_inventory.json');target=Path('data/metadata/E550_physical_observations.json');assert not target.exists()
edge_ids={'1426','1428','1429','1430','1431','1432'};branched_ids={'1429','1431','1601','1602','1603'};upper_mark_ids={'1601','1602','1603'};uncertain_upper_ids={'1423','1427'}
notes={
'1421':'Compact lower loop/arch-like traces and a higher right-curving ending; long upper arc visible but attachment to earlier lower projections cannot be certified. Repeated E548 core exposure.',
'1422':'Several low dark lobes with rightward curved ending; upper arc visible, but faint intervening traces prevent certifying a common path attached to two lower projections.',
'1423':'Low dark lobes and a rightward curved ending; portions of the upper arc are faint, so half-width continuous-path assessment remains uncertain.',
'1424':'Two prominent low lobes with a taller curved ending and long upper arc; no certified second downward attachment to that upper arc.',
'1425':'Several low lobes below a long upper arc/right ending; a common two-attachment structure is not certified from these pixels.',
'1426':'Low lobes and curved ending; extra ink at the far left is cut by the core boundary, and a lower projecting trace approaches the lower edge. Do not silently mask the neighboring ink.',
'1427':'Compact low traces with a right curved ending. The upper path is faint/broken in appearance; continuity and half-width assessment remain uncertain.',
'1428':'Low dark lobes and prominent upper/right arc; additional ink is cut at the core left boundary. One selected box is not a certified isolated glyph.',
'1429':'Tall paired downward stems visibly share an upper crossbar/loop structure. Additional lower-right ink reaches/crosses the core edge. This geometry could belong to one character.',
'1430':'Low dark traces and broad upper/right curve; an additional left-edge trace is visibly cut. Earlier lower traces cannot be certified as attached to the upper arc.',
'1431':'Two tall downward stems visibly share an upper loop/crossbar structure. Neighboring lower-right ink is cut by the core boundary; single versus compound character remains unknown.',
'1432':'Low lobes and a higher curved ending; left-edge extra ink is cut by the box. Upper-arc attachment to two independent lower projections is not certified.',
'1601':'Long lower horizontal path with distinct downward/curved projections and a small upper loop-like mark separated by an apparent pale gap at this display scale. A missed thin connection/underlying trace remains possible.',
'1602':'Long lower horizontal path with two downward projections and a small higher curved mark. Apparent separation is a coarse visual judgment, not proof of pen lift or absence of faint ink.',
'1603':'Long lower path with lower projections and a small upper closed/oval-like mark. The apparent gap does not resolve possible faint connections, writing order or character composition.'}
rows=[]
for r in prepared['rows']:
    identity=r['annotation_id'];assert r['context_status']=='READY'
    rows.append(dict(annotation_id=identity,writing_like_primary_ink='YES',context_adequate='YES',core_edge_connection_or_clipping='YES' if identity in edge_ids else 'NO',visible_upper_path_at_least_half_core_width='UNKNOWN' if identity in uncertain_upper_ids else 'YES',two_distinct_downward_projections_on_same_upper_path='YES' if identity in branched_ids else 'UNKNOWN',detached_upper_mark='YES' if identity in upper_mark_ids else 'NO',observation=notes[identity],primitive_character_count='UNKNOWN',pen_order='UNKNOWN',source_category_or_graph_label_not_opened=True,clipping_scope='Any visible core-edge ink, including neighboring fragments; no subjective removal'))
views=[dict(sheet=s['index'],path=s['image']['path'],file_SHA256=sha(s['image']['path']),source_dimensions=s['image']['size'],requested_detail='original',tool_resize_notice=False,UI_scale_not_independently_measured=True,manual_views=1,annotation_ids=[x['annotation_id'] for x in s['placements']]) for s in prepared['sheets']]
dump(target,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),observer='root, one primed nonexpert; no independent visual validation',rows=rows,views=views,manual_views=3,manual_view_budget_exhausted=True,original_TRAIN_group='f1',native_source_frame=0,source_category_labels_not_opened=True,repeated_first_E548_annotation_exposure=True,no_OCR_character_transcription_sound_or_meaning=True,apparent_detached_mark_caveat='Resolution/contrast/faint traces can conceal a physical connector; not proof of zero connecting ink or pen lift',within_page_selected_shape_dependence=True))
freeze=Path('data/metadata/E550_observation_freeze.json');assert not freeze.exists();paths=[target.as_posix(),'tools/record_E550_inventory_views.py']+[s.as_posix() for s in Path('results/E550/v1').rglob('*') if s.is_file()];dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_grading_and_independent_pixel_audit=True,observation_script_written_after_views=True,bindings={s:sha(s) for s in paths}))

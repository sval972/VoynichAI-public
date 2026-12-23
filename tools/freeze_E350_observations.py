"""Freeze a primed observer's fixed-region notes before gate arithmetic."""
from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit

reg=load('data/metadata/E350_preregistration_v2.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
records=load('results/E350/v2/acquisition_records.json')
def obj(position,category,box,features,uncertainty):
    return dict(position=position,category=category,raw_box=box,features=features,uncertainty=uncertainty,box_is_approximate=True,not_segmentation_ground_truth=True)
observations=dict(recorded_utc=datetime.now(timezone.utc).isoformat(),observer='root, single primed observer; no independent palaeographic or zoological qualification',
    source_bindings={r['path']:r['sha256'] for r in records},display_bindings={r['display_path']:r['display_sha256'] for r in records},
    source_order=['f71r','f71v_f72r_compound'],
    views=[dict(source_id='f71r',view_count=2,whole_original_viewed=False,objects=[
        obj(1,'UNRESOLVED',[1010,1500,1560,2055],['strongly coiled horns','elongated quadruped body','four apparent legs with hoof-like ends','short tail to right','head directed left toward green plant-like patch'],['horned/hoofed is insufficient for BOVINE','coiled horns and outlined fleece-like body admit an ovine-like rival; no species identification'])]),
      dict(source_id='f71v_f72r_compound',view_count=3,whole_original_viewed=False,panel_to_folio_mapping=None,objects=[
        obj(1,'UNRESOLVED',[1145,1245,1655,1680],['coiled horns','pale quadruped body','legs with hoof-like ends','tail at right','head left beside green patch'],['bovine versus ovine-like interpretation unresolved','physical leftmost roundel; no inferred folio label']),
        obj(2,'UNRESOLVED',[2950,1220,3440,1625],['solid red elongated quadruped body','pale head pointing left','horn-like head projections','legs with hoof-like ends','tail at right'],['bovine-like appearance remains single-observer uncertain taxonomy','horns and hooves do not independently exclude other horned quadrupeds']),
        obj(3,'HUMAN_PAIR',[4890,1195,5335,1650],['two upright clothed bodies','two distinct human-like heads','arms reaching toward one another','green clothing on left figure','blue pleated clothing on right figure'],['gender, zodiac name, month and textual role not assigned']),
        obj(4,'ARTHROPOD',[6800,1270,7180,1620],['red compact bodies','multiple lateral appendages','pincer-like or branched appendage ends'],['appears paired/stacked; count and zoological taxon unverified','no zodiac or month name assigned'])])],
    incidental_uncertainties=[dict(kind='underlying writing near irregular hole',source_id='f71v_f72r_compound',ownership='UNRESOLVED',interpreted=False,letters_or_words_recorded=False),dict(kind='ordinary-script-looking central annotations',chronology='UNRESOLVED',ownership='UNRESOLVED',interpreted=False,letters_or_words_recorded=False),dict(kind='surrounding circular script and figures',within_frozen_envelopes=True,lexical_interpretation=False,focal_inventory_scope_only=True)],
    exposure_notes=['Initial displays: portrait then compound; compound displayed again in the previous context, then once in resumed context; portrait once again in resumed context. Exact pixels/envelopes unchanged. Tool resized wide previews, final wide preview was 2048x465; no new crop or enhancement.', 'A provisional unfrozen context summary described the compound order incorrectly as arthropod/quadruped/quadruped/human. Reinspection of the same frozen envelope corrected that memory before this inventory freeze: quadruped/quadruped/human/arthropod. No earlier frozen object inventory is overwritten.'],
    interpreted_objects_limited_to_named_TRAIN_spread=True,foreign_or_underlying_writing_uninterpreted=True,
    no_native_words_transcribed=True,no_lexical_assignment=True,no_extra_crop_or_source=True,
    uncertain_category_not_repaired_to_prediction=True,no_independent_visual_replication=True)
paths=['data/metadata/E350_observations_v1.json','tools/freeze_E350_observations.py']
out=Path(paths[0]); assert not out.exists()
dump(out,observations)
freeze=Path('data/metadata/E350_observation_freeze_v1.json'); assert not freeze.exists()
dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_gate_arithmetic=True,notes_are_primed_not_independent=True))
registration_commit('E350_observations_v1',paths+[freeze.as_posix()],'Freeze all fixed-region objects and uncertainties before illustration prediction grading')
print('Frozen E350 fixed-region observation ledger before grading')

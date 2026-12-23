from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
reg=load('data/metadata/E353_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
note=dict(recorded_utc=datetime.now(timezone.utc).isoformat(),source='data/images/E350/f71r_original.jpg',source_sha256=sha('data/images/E350/f71r_original.jpg'),view_count=1,raw_dimensions=[2793,3762],tool_preview_dimensions=[1376,1853],raw_page_already_TRAIN_and_documentary_exposed=True,observer='root single primed observer, not independent expert',
    target=reg['selected_pair']['locus_id'],complete_supplied_literals_retained=True,
    candidate_spans=[dict(position=1,raw_box=[410,1000,700,1280],box_approximate_not_mask=True,role='outer upper-left figure/star vicinity',observation='two separated writing groups arranged diagonally, apparent raised stroke in first group and repeated short shapes in second',compatibility='plausible with the supplied two-token pattern; complete physical glyph identity unverified',clock_hypothesis='approximately upper-left sector under usual clock orientation; centre/ring convention unverified',uncertainties=['full five-codepoint first-token match not independently certified','second-token repeated shapes do not certify four atomic signs','gap could separate tokens or adjacent short captions','no explicit writing-to-object connector certified']),
      dict(position=2,raw_box=[585,1070,880,1430],box_approximate_not_mask=True,role='nearby circumferential writing',observation='continuous curved writing also occupies the upper-left sector',compatibility='not a certified target match; retained as a competing location-role possibility',uncertainties=['clock note does not specify radius or text role by itself','unrelated words not transcribed']),
      dict(position=3,raw_box=[1080,1120,1400,1260],box_approximate_not_mask=True,role='inner figure/star label vicinity',observation='another short writing group near an inner figure/star',compatibility='not a certified complete target match; different radius remains a location ambiguity',uncertainties=['inner versus outer radius cannot be settled by clock syntax alone','unrelated words not transcribed'])],
    full_complete_glyph_sequence_certified=False,unique_target_span_certified=False,unique_depicted_element_association_certified=False,
    incidental_ownership=[dict(region='thin writing fragments at left binding/adjacent-leaf edge',ownership='UNRESOLVED',interpreted=False,transcribed=False),dict(region='central ordinary-script annotation and page number',chronology='UNRESOLVED',semantic_use=False,transcribed=False)],
    no_targeted_crop_rotation_or_second_view=True,no_unrelated_native_strings_transcribed=True,no_phonetic_or_language_or_month_assignment=True,no_source_comment_used_as_image_truth=True,no_semantic_reading=True,
    inference='A plausible multi-group location is available for later qualified observation; source clock metadata does not certify a unique text-to-picture relationship.')
out=Path('data/metadata/E353_physical_observations_v1.json'); assert not out.exists(); dump(out,note)
paths=[out.as_posix(),'tools/freeze_E353_physical_observations.py']
freeze=Path('data/metadata/E353_observation_freeze_v1.json'); assert not freeze.exists(); dump(freeze,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_grade=True,not_independent_glyph_or_semantic_validation=True))
registration_commit('E353_observations',paths+[freeze.as_posix()],'Freeze plausible TRAIN label spans and unresolved full glyph/object correspondence before grading')
print('E353 physical candidates and unresolved correspondences frozen')

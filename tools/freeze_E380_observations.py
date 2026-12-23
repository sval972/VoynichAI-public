from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E380_preregistration.json');r=load('results/E380/acquisition_receipt.json');region=load('data/metadata/E380_detail_region_freeze.json');crops=load('results/E380/inspection/crop_receipts.json')
p=Path('data/metadata/E380_physical_observations_v1.json');assert not p.exists()
obs=dict(recorded_utc=datetime.now(timezone.utc).isoformat(),source_sha256=r['sha256'],source_size=r['actual_size'],whole_views=1,detail_views=2,budget_closed=True,same_primed_nonexpert_observer=True,whole_view=region['whole_view_observation'],entry_observations=[
dict(entry=1,supplied='HERBA DE Q(UI) FIT ALOEN',approximate_raw_label_regions=[[38,234,93,254],[151,234,182,254]],location_supported=True,ordered_prefix_suffix_correspondence_supported=True,complete_supplied_correspondence_supported=False,expanded_ui_not_independently_read=True,visible_q_abbreviation_identity_unknown=True,note='Two text groups flank lower foliage at the same approximate height. Catalogue-guided first phrase and terminal word are visually compatible, but tiny internal marks/abbreviation cannot be independently resolved. No exact diplomatic literal asserted.'),
dict(entry=2,supplied='LIGNUM ALOE',approximate_raw_label_regions=[[174,487,249,505]],location_supported=True,primed_ordered_correspondence_supported=True,complete_diplomatic_transcription_certified=False,note='Bottom-frame text group is compatible with the supplied two words beneath the scene with branches. Letter strokes are small; primed matching is not independent transcription.')],
separate_caption_contexts_supported=True,exclusive_modern_taxon_binding_certified=False,first_context='Large left plant and its lower foliage/root region',second_context='Bottom of common illustration frame below branches and stream scene',both_within_one_common_frame=True,no_claim_of_two_independent_sources=True,complete_atomic_glyph_partition=False,intrinsic_physical_unit_counts=[None,None],original_master_resolution_unknown=True,advertised_derivative_too_small_for_complete_first_inscription=True,no_extra_image_or_new_label_inspection=True,no_new_native_content_or_word_meanings=True,final_predictions=dict(K1='PENDING_RETENTION',K2='UNKNOWN',K3='PASS',K4='UNKNOWN'))
dump(p,obs);bindings={'data/metadata/E380_preregistration.json':sha('data/metadata/E380_preregistration.json'),'data/metadata/E380_detail_region_freeze.json':sha('data/metadata/E380_detail_region_freeze.json'),r['path']:r['sha256']}
bindings.update({c['path']:c['sha256'] for c in crops})
dump(Path('data/metadata/E380_observation_freeze.json'),dict(frozen_utc=datetime.now(timezone.utc).isoformat(),observation_sha256=sha(p),bindings=bindings,physical_reading_not_independent=True))
print('E380 limited derivative observations frozen; full first inscription and abbreviation UNKNOWN')

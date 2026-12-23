from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
out=Path('results/E722/v1');binding=load(out/'view_source_binding.json');now=datetime.now(timezone.utc).isoformat()
dest=out/'view_receipt.json';assert not dest.exists()
dump(dest,dict(utc=now,view_index=1,view_cap=1,view_path=binding['view_path'],view_sha256=binding['view_sha256'],tool='view_image',detail='original',observed_tool_clock_utc='2026-10-16 16:14:34 UTC',displayed_dimensions=[2278,3435],network_requests=0,source_page_previously_exposed=True,source_transcriptions_primed=True,no_additional_crop_or_zoom=True))
def zone(identifier,rect,description):
    l,t,r,b=rect;return dict(id=identifier,view_rectangle_approx=rect,source_rectangle_approx=[l+218,t+150,r+218,b+150],description=description)
obs=dict(utc=now,target='f88r.13',page='f88r',physical_group='f88',split='train',views=1,network_requests=0,
    source_sha256=binding['source_sha256'],view_sha256=binding['view_sha256'],view_pixel_sha256=binding['view_pixel_sha256'],
    primed_inputs=dict(ZL_literal='oram',IT_literal='oram',nominal_role='Lf',ordinal_in_source_label_list=8,source_label_rows=15,physical_reading_order_verified=False,known_E045_page_and_different_prose_tail_exposure=True),
    P1='PASS_DESCRIPTIVE_ZONE_SEPARATION',P2='UNKNOWN',P3='NOT_READY',
    observations=[
        'Short isolated writing clusters are distinguishable from three visible denser horizontal text bands and from leaf/root-like drawings.',
        'Decorated stacked container-like forms run along the left side. Drawings and short text clusters occupy bands between/above longer text.',
        'Short writing often lies near roots or leaves, but proximity alone does not establish object ownership or plant-name semantics.',
        'The eighth-of-fifteen source-list cue is not independently registered to an image reading order. Multiple small clusters remain plausible without certified glyph reading.',
        'The fixed main-page envelope clips some far-right writing/drawing context. It was not expanded; the full visible label inventory is not certified.'
    ],
    prose_zones=[zone('PROSE_UPPER',[330,690,2130,1110],'First dense text band; approximate spatial region, not an independently verified paragraph boundary.'),zone('PROSE_MIDDLE',[400,1685,2140,2055],'Second dense text band.'),zone('PROSE_LOWER',[360,2445,2070,2900],'Third dense text band.')],
    candidate_localization_alternatives=[zone('C1',[610,1250,730,1325],'A small cluster near the second drawing band could be consistent with the ordinal cue under an assumed left-to-right ordering; exact glyph correspondence is not certified.'),zone('C2',[705,245,850,320],'Another short upper-band cluster remains an alternative under uncertain visual reading/source-to-layout order. Not substituted as a new target.')],
    unique_candidate_cluster=None,unique_candidate_drawing=None,
    target_physical_literal_reading=None,physical_character_identity_certified=False,
    drawing_ownership_certified=False,historical_plant_name=None,modern_taxon=None,sounds=None,native_meaning=None,
    limitations=['One primed whole-page view by the same research agent, not independent palaeography.','Approximate rectangles are observations, not ground-truth glyph segmentation or training annotations.','P1 establishes visible zone distinctions only. UNKNOWN target localization prevents a candidate-specific object claim.','Whole-work/page development exposure and source-role uncertainties remain.'],
    one_view_scope_closed=True,source_pixels_changed=False,additional_detail_views=0,new_crops_after_view=0,external_queries_after_view=0)
dump(out/'visual_observations.json',obs)
paths=[dest.as_posix(),(out/'visual_observations.json').as_posix(),'tools/capture_E722_visual_observations.py']
dest=Path('data/metadata/E722_observations_freeze.json');assert not dest.exists();dump(dest,dict(utc=now,immediate_after_one_view_before_followup=True,bindings={p:sha(p) for p in paths}))
print(dict(P1=obs['P1'],P2=obs['P2'],P3=obs['P3'],views=1,source_query_or_new_target=False))

from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E134/v1');profiles=load(O/'profiles.json');records=load(O/'crop_manifest.json')
reviews=[dict(id='f15v_1',single_line=False,contamination=['neighboring lower-line stroke fragments near bottom'],clipping='right edge close to final tail; completeness not certified',plant_ink='possible right-edge drawing proximity; not independently isolated'),dict(id='f16r_1',single_line=False,contamination=['second-line tall strokes near bottom','central colored plant intersects rectangle'],clipping='no full-line completeness certification; interleaved drawing retained',plant_ink='directly visible central drawing'),dict(id='f16r_10',single_line=False,contamination=['preceding line at top','following-line strokes near bottom','plant fragment at right'],clipping='current lower strokes near bottom boundary',plant_ink='directly visible right-edge fragment')]
for x in reviews:x.update(reader='primed assistant',viewed='fixed_line_review.png',independent_annotation=False,threshold_rescue=False)
dump(O/'manual_review.json',reviews)
summary=[]
for c in records:
 zs=[x for x in profiles if x['id']==c['id']];ws=load(O/(c['id']+'_witnesses.json'))
 summary.append(dict(id=c['id'],otsu_threshold=c['otsu_threshold'],counts={str(x['gap']):len(x['segments']) for x in zs},stable_count=len({len(x['segments']) for x in zs})==1,foreground_fraction=zs[0]['foreground_fraction'],witnesses=[dict(source=x['source_id'],segments=len(x['segments']),certain=sum(b=='certain' for b in x['boundaries']),boundaries=x['boundaries'],flags=x['flags'],raw=x['raw_source_lines']) for x in ws]))
dump(O/'summary.json',summary);dump(O/'decision.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),primary_readiness_prediction_pass=False,isolated_lines=0,total_lines=3,stable_segmentation_counts=0,image_word_labels_certified=False,primary_evidence='primed manual exact-crop review',secondary_evidence='fixed global Otsu and all3cutoffs; no ground truth',branch='automatic global rectangular word segmentation unready',next='manual uncertainty-preserving word/boundary annotation on selected training images'))
print(summary)
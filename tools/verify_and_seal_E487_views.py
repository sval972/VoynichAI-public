from pathlib import Path
import sys,hashlib
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/E487_preregistration.json');f=load('data/metadata/E487_view_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
ledger=load('results/E487/v1/view_ledger.json');obs=load('results/E487/v1/observer_record.json');assert len(ledger)==obs['manual_views']==2 and not obs['tool_resize_notice'] and obs['native_views']==0
checked=0
for r in ledger:
 with Image.open(r['source']) as im:
  rgb=im.convert('RGB');w,h=rgb.size;assert [w,h]==r['source_dimensions'];nh=(1800*h+w//2)//w;reference=rgb.resize((1800,nh),Image.Resampling.LANCZOS)
  with Image.open(r['output']) as actual:
   assert list(actual.size)==r['output_dimensions']==[1800,nh] and actual.mode=='RGB' and actual.tobytes()==reference.tobytes()
   assert hashlib.sha256(actual.tobytes()).hexdigest()==r['RGB_decoded_sha256'] and sha(r['output'])==r['output_sha256'];checked+=1800*nh
  reference.close();rgb.close()
dump(Path('results/E487/v1/view_audit.json'),dict(status='pass',replayed_output_pixels=checked,shared_Pillow_resampler=True,original_detail_two_views=True,no_resize_notice=True,observer_not_independent_blinded=True))
report='reports/E487_HISTORICAL_WHOLE_PAGE_OBSERVATIONS_REPORT.md'
Path(report).write_text('''# E487 — Upper strokes visible in the fragment; the second face is ornamental

Two fixed whole-page views,1800×1622and1800×1096,original tooldetail/no resize notice. First Śāradā face has coarse visible primary handwriting on a heavily damaged fragment, including recurrent horizontal upper strokes. We do not count physical glyphs or infer upper-stroke continuity across word spaces, reading direction, values or meanings. Second fixed Jainanāgarī1rface shows an ornamental design and no obvious primary writing band; it is refused as a handwriting sample for this face. Its other faces remain unexamined. Institutional script names are prior catalog labels, not classifications recovered from these views.

This is an exploratory, single-observer, primed source-readiness observation. H012is neither confirmed nor refuted: there was no matched native measurement or cross-script control. Similar strokes can occur in unrelated writing systems. The second E486exactwidth refusal remains unchanged; actual3999raster is used only for this coarse face-role observation, no original coordinate map. Both sources remain later than the likely Voynich period, one tentatively dated. No normalization, transcription, glyph inventory or native/protected exposure.

All4,892,400display pixels reproduce the fixed whole-raster reduction, with exact dimensions/decodedhashes; shared Pillowresampler and the same observer, not independent paleographic validation. Two historicalsource views, zero nativeviews. Next use the second manuscript's next fixed numbered face under a new bounded primary-text readiness protocol; do not select by resemblance or replace damagedŚāradāleaf. Later joining tests need objective ink/shape definitions and negative controls before native comparison.

## Plain-language explanation

**Question.** Do the two selected faces actually show handwriting that can help investigate the Indian-script clue?

**Approach.** We looked at the entire fixed pages, without searching for letters that resemble Voynich.

**Findings.** The damaged Śāradā page does have repeated upper horizontal strokes. The other face is a decorative frontispiece, so it cannot serve as a handwriting sample.

**Limitations.** Upper strokes alone do not identify a language. This was a small, unblinded observation, not a comparative test or decoding result.

**Next step.** Check the next fixed face for primary writing, then define measurable joining features and controls before comparing Voynich.
''',encoding='utf8')
dump(Path('results/E487/retention_validation.json'),dict(status='preserved_exploratory_page_readiness',manual_views=2,native_views=0,coarse_primary_text_ready_cases=[0],ornamental_face_cases=[1],H012_tested=False,original_E486_refusal_unchanged=True))
print(dict(sealed=seal('E487',report,'E487 two wholehistoricalviews: damagedŚāradāupperstrokesvisible, Jaina1rornamental/no primarywriting. Exact4,892,400displaypixels checked, no nativeviews/H012confirmation.', ['tools/verify_and_seal_E487_views.py'],'Primed exploratory page-role readiness; shared-library display replay, not comparative script identification',bindings)))

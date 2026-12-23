from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
import sys,unittest,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.approved_page_extraction import extract_page
from tests.test_approved_page_extraction import ApprovedPageExtractionTests
start=time.perf_counter();p=load('data/metadata/E722_preregistration.json')
for n in ('preregistration','code_freeze'):verify_bindings(load('data/metadata/E722_'+n+'.json')['bindings'])
out=Path('results/E722/v1');assert not out.exists();out.mkdir(parents=True)
suite=unittest.defaultTestLoader.loadTestsFromTestCase(ApprovedPageExtractionTests);tested=unittest.TextTestRunner(verbosity=2).run(suite);assert tested.wasSuccessful()
assert sha(p['source'])==p['expected_source_sha256']==load('results/E045/report_artifact_manifest.json')['hashes'][p['source']]
assert load('data/metadata/E045_visual_exposure.json')['viewing_envelopes'][p['page']]==p['envelope']
old=next(r for r in load('results/E045/v1/acquisition.json')['images'] if r['page']==p['page'])
selection=load('results/E721/v1/source_selection.json');assert old['path']==p['source'] and old['url']==selection['image_uri'] and old['canvas_id']==selection['canvas_id'] and old['dimensions']==p['expected_source_dimensions']
assert old['status']=='acquired' and old['sha256']==p['expected_source_sha256']
with Image.open(p['source']) as im:
    assert im.format=='JPEG' and list(im.size)==p['expected_source_dimensions'] and im.mode=='RGB';im.load();a=extract_page(im,p['envelope']);assert list(a.size)==p['expected_view_dimensions'];pixelsha=sha256(a.tobytes()).hexdigest();dest=out/'approved_page_exact.png';assert not dest.exists();a.save(dest)
dump(out/'view_source_binding.json',dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,source_path=p['source'],source_sha256=sha(p['source']),source_dimensions=p['expected_source_dimensions'],envelope=p['envelope'],view_path=dest.as_posix(),view_sha256=sha(dest),view_dimensions=p['expected_view_dimensions'],view_mode='RGB',view_pixel_sha256=pixelsha,coordinate_rule='source_x=view_x+218;source_y=view_y+150;half-open rectangles',fixtures=tested.testsRun,exhaustive_fixture_rectangles=150,network_requests=0,views_so_far=0,known_prior_page_exposure=True,source_pixels_resampled_or_enhanced=False,seconds=time.perf_counter()-start))
assert time.perf_counter()-start<p['phase_seconds'];print(load(out/'view_source_binding.json'))

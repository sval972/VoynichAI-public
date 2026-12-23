from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
source=Path('src/imaging/raster_metadata_gate.py').read_text(encoding='utf8')
old="row=dict(width=im.width,height=im.height,mode=im.mode,frames=im.n_frames,"
new="row=dict(width=im.tag_v2.get(256),height=im.tag_v2.get(257),reported_width=im.width,reported_height=im.height,mode=im.mode,frames=im.n_frames,"
assert old in source;source=source.replace(old,new);target=Path('src/imaging/raster_metadata_gate_v2.py');assert not target.exists();target.write_text(source,encoding='utf8')
tests=Path('tests/test_raster_metadata_gate.py').read_text(encoding='utf8').replace('src.imaging.raster_metadata_gate import','src.imaging.raster_metadata_gate_v2 import')
needle="    def test_mismatch(self):"
extra="    def test_oriented_dimensions_separate(self):\n        r=inspect_tiff_header(self.save(orientation=6),4,3)\n        self.assertEqual((r['width'],r['height']),(4,3));self.assertEqual((r['reported_width'],r['reported_height']),(3,4));self.assertEqual(r['status'],'REFUSED_ORIENTATION_TRANSFORM')\n"
assert needle in tests;tests=tests.replace(needle,extra+needle);target=Path('tests/test_raster_metadata_gate_v2.py');assert not target.exists();target.write_text(tests,encoding='utf8')
run=Path('tools/run_E539_gate.py').read_text(encoding='utf8').replace('src.imaging.raster_metadata_gate import','src.imaging.raster_metadata_gate_v2 import').replace('data/metadata/E539_preregistration.json','data/metadata/E539_preregistration_v2.json').replace('results/E539/v1','results/E539/v2').replace('tests.test_raster_metadata_gate\'','tests.test_raster_metadata_gate_v2\'').replace('Ran 19 tests','Ran 20 tests').replace('fixtures=19','fixtures=20');target=Path('tools/run_E539_gate_v2.py');assert not target.exists();target.write_text(run,encoding='utf8')
audit=Path('tools/verify_E539_gate.py').read_text(encoding='utf8').replace('data/metadata/E539_preregistration.json','data/metadata/E539_preregistration_v2.json').replace('data/metadata/E539_output_binding_v1.json','data/metadata/E539_output_binding_v2.json').replace('results/E539/v1','results/E539/v2');target=Path('tools/verify_E539_gate_v2.py');assert not target.exists();target.write_text(audit,encoding='utf8')

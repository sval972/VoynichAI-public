"""Preserve E435; create separate API acquisition/audit entrypoints before registration."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import sha,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
old={'tools/'+name:sha('tools/'+name) for name in ['acquire_E435_frame_plausibility.py','freeze_E435_source_outputs.py','prepare_E435_fixed_region_crop.py','verify_E435_frame_plausibility.py']}
created={}
for src in old:
    dst=src.replace('E435','E436');assert not Path(dst).exists()
    text=Path(src).read_text(encoding='utf8').replace('E435','E436')
    text=text.replace('tools.E436_region_geometry','tools.E435_region_geometry').replace('tests.test_E436_region_geometry','tests.test_E435_region_geometry')
    if src.endswith('acquire_E435_frame_plausibility.py'):
        text=text.replace('(u.netloc,u.path)!=(self.original.netloc,self.original.path)', '(u.netloc,u.path,u.query)!=(self.original.netloc,self.original.path,self.original.query)')
        text=text.replace("if name=='polygons.json':validate", "if name=='raw_candidate.jpg':assert r['headers'].get('Content-Type',r['headers'].get('content-type','')).split(';')[0].lower().startswith('image/'),'Non-image response: preserved, no polygon request or interpretation'\n        if name=='polygons.json':validate")
        text=text.replace("image=get('raw_candidate.jpg',p['source_url'],p['maximum_image_bytes']);polygon=get('polygons.json',p['polygon_url'],p['maximum_polygon_bytes']);from PIL import Image", "image=get('raw_candidate.jpg',p['source_url'],p['maximum_image_bytes']);from PIL import Image")
        text=text.replace("source=json.loads(polygon.read_text", "polygon=get('polygons.json',p['polygon_url'],p['maximum_polygon_bytes']);source=json.loads(polygon.read_text")
        text=text.replace('no_other_images_tables_API_glosses_fonts_or_external_code_execution','no_other_images_tables_API_except_fixed_public_image_route_glosses_fonts_or_external_code_execution')
    if src.endswith('verify_E435_frame_plausibility.py'):
        text=text.replace("assert len(rows)==2 and all(r['status']=='pass' for r in rows);", "assert len(rows)==2 and all(r['status']=='pass' for r in rows);assert rows[0]['headers'].get('Content-Type',rows[0]['headers'].get('content-type','')).split(';')[0].lower().startswith('image/');")
    Path(dst).write_text(text,encoding='utf8');created[dst]=sha(dst)
verify_bindings(old);dump(Path('data/metadata/E436_entrypoint_derivation.json'),dict(original_E435_preserved=old,created=created,changes=['Separate experiment/output/guard IDs','Only documented public image API URL registered elsewhere','Exact query preserved on redirect','Image MIME required, image decoded before polygon request','Same qualified E435 exact geometry helpers and 21 tests']))
print(created)

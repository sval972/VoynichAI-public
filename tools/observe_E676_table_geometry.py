from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.table_grid_geometry import grid_geometry
from PIL import Image
for n in ['preregistration','recursive_v3_output_freeze','geometry_method_freeze']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
suite=unittest.defaultTestLoader.discover('tests',pattern='test_table_grid_geometry.py');assert suite.countTestCases()==6;r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful()
out=Path('results/E676/v1/GEOMETRY');out.mkdir(exist_ok=False);records=[]
for page,path,box,h,v in [(3,'results/E676/v1/FRAMING/paper_page_03.png',(140,140,590,1140),380,700),(7,'results/LR080/v1/FRAMING_V2/paper_page_07.png',(700,140,1132,1325),350,800)]:
    with Image.open(path) as im:g=grid_geometry(im,box,h,v);width,height=im.size
    records.append(dict(pdf_page=page,image_path=path,image_sha256=sha(path),image_width=width,image_height=height,coordinate_unit='Original160dpiPNGpixel coordinates; no crop/resize',geometry=g))
dump(out/'observed_table_grid_lines.json',dict(records=records,fixtures=6,geometry_adapted_after_whole_page_review=True,no_code_value_join_or_answer_comparison=True));print(records)

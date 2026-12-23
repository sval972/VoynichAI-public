from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump
O=Path('results/E142/v1')
dump(O/'manual_review.json',dict(selected=[0,1,2,3,24,25,55,56],view='polygon_review.png',reviewer='primed project assistant',independent_paleographic_review=False,glyph_truth_certified=False,source_polygons_improve_display_separation=True,ownership_or_complete_ink_retention_certified=False,observations='Fixed displays retain main text bands while masking substantial surrounding regions. Clipped/retained small marks and neighboring strokes remain uncertain; no contour edits or character assignments.',source_coordinates_modified=False))

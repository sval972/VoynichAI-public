from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
path='papers/component_cipher_controls/v0.10/figures/dictionary_superset_ambiguity.png';target=Path('data/metadata/E538_figure_visual_review.json');assert not target.exists()
dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),figure_path=path,figure_sha256=sha(path),labels_scope_and_points_readable=True,review='Viewed generated1800x900figure: all five point labels, both axes, supplied-rule/vocabulary subtitle and dependent-control/no-manuscript-reading footnote readable without clipping',source_or_native_pixels_viewed=0,generated_figure_views=1))

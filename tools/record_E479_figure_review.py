from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E479_figure_visual_review.json');assert not p.exists()
figure='papers/component_cipher_controls/v0.8/figures/continuation_consensus.png'
dump(p,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),figure_path=figure,
 figure_sha256=sha(figure),generated_figure_views=1,source_pixels_viewed=False,
 all_categories_counts_and_separate_denominators_readable=True,
 neither_cropped_labels_nor_overlapping_count_annotations=True,
 observer_review_not_external_peer_review=True))

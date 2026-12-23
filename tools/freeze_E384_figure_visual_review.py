from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E384_figure_visual_review.json');assert not p.exists()
figure='papers/component_cipher_controls/v0.7/figures/known_lexical_controls.png'
dump(p,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),figure_path=figure,figure_sha256=sha(figure),views=1,requested_detail='original',source_size=[1980,900],all_panels_labels_counts_and_distinct_denominators_readable=True,all_four_views_and_zero_counts_preserved=True,positive_and_omission_totals_not_conflated=True,overlapping_omissions_not_independent_errors_notice_visible=True,no_native_rate_or_language_scores=True,generated_figure_only_no_source_pixels=True))
print('E384 source-bound generated figure visual review frozen')

from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/plot_E278_historical_unpaired_choice.py');new=Path('tools/plot_E278_historical_unpaired_choice_v2.py');assert not new.exists()
s=old.read_text(encoding='utf-8').replace('unpaired_rates_comparison.png','unpaired_rates_comparison_v2.png').replace('plot_provenance.json','plot_provenance_v2.json').replace('figsize=(10.6,4.5)','figsize=(12.6,4.5)')
s=s.replace("axes[1].bar(names+['Direct\\nobserved text'],losses","axes[1].bar(['Uniform\\nrates','Latent\\nrates','Supervised\\nposition','Direct\\nRAW'],losses")
s=s.replace("h('tools/plot_E278_historical_unpaired_choice.py')","h('tools/plot_E278_historical_unpaired_choice_v2.py')")
new.write_text(s,encoding='utf-8');dump(Path('results/E278/v1/plot_layout_amendment.json'),dict(original_plot_sha256=sha('results/E278/v1/unpaired_rates_comparison.png'),original_code_sha256=sha(old),new_code_sha256=sha(new),first_visual_QA='right-panel tick labels overlap',correction='wider figure and shorter right-panel labels; all numeric inputs and values unchanged',before_v2_plot=True,initial_shell_preparation_parser_failure_no_file_changes=True))

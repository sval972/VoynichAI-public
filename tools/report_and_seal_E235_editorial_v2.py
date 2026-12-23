from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import seal
source=Path('reports/E235_NORMALIZED_CHARACTER_PARSE_REPORT.md')
assert sha(source)==load('results/E235/report_artifact_manifest.json')['hashes'][source.as_posix()]
old='Fourteen of sixteen matching zero/loss text-kind groups here are not independent research corpora; all cases reuse the same small adaptively exposed practice set.'
text=source.read_text(encoding='utf-8');assert text.count(old)==1
text=text.replace(old,'All groups reuse the same small adaptively exposed practice set; they are not independent research corpora.')
text+='\n## Editorial edition v2\n\nThis edition corrects one unsupported sentence about the number of dependent groups. The correct exposure statement applies to all groups. The original report and all numeric outputs, gates and code remain preserved and unchanged. This is an editorial correction, not a new experiment.\n'
p=Path('reports/E235_NORMALIZED_CHARACTER_PARSE_REPORT.v2.md');assert not p.exists();p.write_text(text,encoding='utf-8')
O=Path('results/E235_editorial_v2');O.mkdir(exist_ok=True)
dump(O/'validation.json',dict(status='pass',original_report_sha256=sha(source),corrected_report_sha256=sha(p),single_exposure_sentence_corrected=True,no_scientific_result_or_code_change=True,original_preserved=True))
n=seal('E235_editorial_v2',p.as_posix(),'E235 explanatory edition v2 corrects an unsupported group-count sentence; all groups reuse the exposed practice set. Original report/results/failure gates preserved. No new experiment.',[],'editorial exposure correction only; original sealed report preserved')
print(dict(status='sealed',paths=n))

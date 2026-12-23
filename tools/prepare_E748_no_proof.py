from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('src/statistics/pinned_sat_adapter.py');target=Path('src/statistics/pinned_sat_adapter_no_proof.py');assert not target.exists();text=source.read_text(encoding='utf8');assert text.count('with_proof=True')==1;target.write_text(text.replace('with_proof=True','with_proof=False'),encoding='utf8')
dump(Path('data/metadata/E748_adapter_copy.json'),dict(utc=datetime.now(timezone.utc).isoformat(),source=source.as_posix(),source_sha256=sha(source),derived=target.as_posix(),derived_sha256=sha(target),old='with_proof=True',new='with_proof=False',occurrences=1,no_other_changes=True))

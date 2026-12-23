from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/LR076_metadata_source_freeze.json');verify_bindings(p['bindings']);raw=Path(p['metadata_body']).read_bytes();lines=raw.splitlines();counts=collections.Counter(line.count(b'\t')+1 for line in lines[1:]);out=Path('results/LR076/v1/framing_diagnostic.json');assert not out.exists();dump(out,dict(source_sha256=sha(p['metadata_body']),physical_lines=len(lines),header_fields=lines[0].count(b'\t')+1,raw_field_count_histogram=dict(counts),UTF8_decode_pass=bool(raw.decode('utf-8-sig')),NUL_bytes=raw.count(b'\x00'),CRLF_sequences=raw.count(b'\r\n'),LF_bytes=raw.count(b'\n'),quote_bytes=raw.count(b'"'),metadata_framing_only_no_cell_text_output=True));print(load(out))

from pathlib import Path
import gzip,json
rows=[json.loads(t) for t in gzip.decompress(Path('results/E193/v1/reference_records.jsonl.gz').read_bytes()).decode('utf8').splitlines()]
for z in rows:
 if z['literal_base_id'] in ('eng','heb','arb','deu'):
  print(z['name'],repr(z['reference_decoding']['DOCUMENTARY_HEADER_REFERENCE']['text'][:400]))

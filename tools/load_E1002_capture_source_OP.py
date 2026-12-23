from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];p=R/'data/metadata/E1002_capture_code.js.txt';raw=p.read_bytes();assert len(raw)<=16384
print(json.dumps(dict(path=p.relative_to(R).as_posix(),bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),code=raw.decode('utf8')),ensure_ascii=True))

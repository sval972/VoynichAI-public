from pathlib import Path
import json, sys
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
D = Path('literature/raw/LR015_tool_chunks')
manifest = []
for row in load(D/'chunk_order.json'):
    text = ''.join(json.loads((D/p).read_text(encoding='utf-8')) for p in row['chunks'])
    assert len(text.encode('utf-16-le'))//2 == row['utf16_length']
    p = Path('literature/raw')/(row['key']+'.txt')
    if p.exists():
        assert p.read_bytes() == text.encode('utf-8')
    else:
        p.write_text(text, encoding='utf-8', newline='')
    manifest.append(dict(key=row['key'], path=p.as_posix(), sha256=sha(p), utf16_length=row['utf16_length'], utf8_bytes=len(text.encode('utf-8')), chunks={str(D/x).replace('\\','/'):sha(D/x) for x in row['chunks']}))
assert len(manifest) == 5
dump(Path('literature/notes/LR015_retention_manifest.json'), dict(status='pass', sources=manifest, exact_tool_strings_retained=True, queries_used=4, opens_used=5, scope_closed=True))
print(dict(status='retained', tool_strings=5, chunks=sum(len(x['chunks']) for x in manifest), utf16_characters=sum(x['utf16_length'] for x in manifest)))

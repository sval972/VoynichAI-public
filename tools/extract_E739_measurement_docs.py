from pathlib import Path
from datetime import datetime,timezone
import sys,zipfile,zlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E739_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E739_code_freeze.json')['bindings'])
members=reg['members'];assert len(members)==3
raw=Path('literature/raw/E739');der=Path('data/processed/E739_docs');out=Path('results/E739/v1');assert not raw.exists() and not der.exists() and not out.exists();raw.mkdir(parents=True);der.mkdir(parents=True);out.mkdir(parents=True)
headers={r['path']:r for r in load('results/E737/v2/header_inventory.json')['entries']};receipts=[]
with zipfile.ZipFile('data/raw/external_methods/E737/v2/response_body.bin') as archive:
    for name in members:
        h=headers[name];assert h['uncompressed_size']<=262144;body=archive.read(name);assert len(body)==h['uncompressed_size'] and f'{zlib.crc32(body):08x}'==h['crc32']
        p=raw/Path(name).name;p.write_bytes(body);text=body.decode('utf8');lines=text.splitlines();q=der/(p.stem+'_numbered.txt');q.write_bytes(('\n'.join(f'{i+1:04d}: '+line for i,line in enumerate(lines))+'\n').encode('utf8'))
        receipts.append(dict(member=name,bytes=len(body),sha256=sha(p),crc32=h['crc32'],raw_path=p.as_posix(),numbered_path=q.as_posix(),numbered_sha256=sha(q),lines=len(lines),source_bytes_unchanged=True,numbered_derivative_line_endings='LF'))
dump(out/'extraction_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete=True,members_read=3,documents=receipts,geometry_validation_tables_code_images_untouched=True))
paths=[p.as_posix() for root in [raw,der,out] for p in root.iterdir() if p.is_file()];dump(Path('data/metadata/E739_document_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_document_review=True,bindings={q:sha(q) for q in paths}));print([(r['member'],r['bytes'],r['lines']) for r in receipts])

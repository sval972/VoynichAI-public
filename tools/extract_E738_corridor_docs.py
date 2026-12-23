from pathlib import Path
from datetime import datetime,timezone
import sys,zipfile,zlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E738_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E738_code_freeze.json')['bindings'])
selected=load('results/E737/v2/documentation_selection.json')['selected'];assert [r['path'] for r in selected]==['Zenodo_Reproducibility/README.md','Zenodo_Reproducibility/LICENSE.md']
raw=Path('literature/raw/E738');der=Path('data/processed/E738_docs');out=Path('results/E738/v1');assert not raw.exists() and not der.exists() and not out.exists();raw.mkdir(parents=True);der.mkdir(parents=True);out.mkdir(parents=True)
headers={r['path']:r for r in load('results/E737/v2/header_inventory.json')['entries']};receipts=[]
with zipfile.ZipFile('data/raw/external_methods/E737/v2/response_body.bin') as archive:
    for item in selected:
        name=item['path'];header=headers[name];assert header['uncompressed_size']<=262144
        body=archive.read(name);assert len(body)==header['uncompressed_size'] and f'{zlib.crc32(body):08x}'==header['crc32']
        p=raw/Path(name).name;p.write_bytes(body);text=body.decode('utf8');lines=text.splitlines();q=der/(p.stem+'_numbered.txt');q.write_text('\n'.join(f'{i+1:04d}: '+line for i,line in enumerate(lines))+'\n',encoding='utf8')
        receipts.append(dict(member=name,role=item['role'],bytes=len(body),sha256=sha(p),crc32=header['crc32'],raw_path=p.as_posix(),numbered_path=q.as_posix(),numbered_sha256=sha(q),lines=len(lines),strict_UTF8=True,no_normalization=True))
dump(out/'extraction_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete=True,members_read=2,selected_only=True,reference_tables_images_code_untouched=True,documents=receipts))
paths=[p.as_posix() for root in [raw,der,out] for p in root.iterdir() if p.is_file()];dump(Path('data/metadata/E738_document_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_document_content_review=True,bindings={q:sha(q) for q in paths}));print([(r['member'],r['bytes'],r['lines']) for r in receipts])

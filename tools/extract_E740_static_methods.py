from pathlib import Path
from datetime import datetime,timezone
import sys,zipfile,zlib,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E740_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E740_code_freeze.json')['bindings'])
raw=Path('literature/raw/E740');der=Path('data/processed/E740_source');out=Path('results/E740/v1');assert not raw.exists() and not der.exists() and not out.exists();raw.mkdir(parents=True);der.mkdir(parents=True);out.mkdir(parents=True)
headers={r['path']:r for r in load('results/E737/v2/header_inventory.json')['entries']};receipts=[]
with zipfile.ZipFile('data/raw/external_methods/E737/v2/response_body.bin') as archive:
    for name in reg['members']:
        h=headers[name];assert h['uncompressed_size']<=262144;body=archive.read(name);assert len(body)==h['uncompressed_size'] and f'{zlib.crc32(body):08x}'==h['crc32'];p=raw/Path(name).name;p.write_bytes(body)
        text=body.decode('utf8');lines=text.splitlines();q=der/(p.stem+'_numbered.txt');q.write_bytes(('\n'.join(f'{i+1:04d}: '+line for i,line in enumerate(lines))+'\n').encode('utf8'));tree=ast.parse(text)
        defs=[dict(name=n.name,line=n.lineno,end=n.end_lineno,kind=type(n).__name__) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
        receipts.append(dict(member=name,bytes=len(body),sha256=sha(p),crc32=h['crc32'],raw_path=p.as_posix(),numbered_path=q.as_posix(),numbered_sha256=sha(q),lines=len(lines),AST_top_level_definitions=defs,external_source_imported_or_executed=False))
dump(out/'extraction_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),complete=True,members_read=2,documents=receipts,external_execution=False,native_corpus_or_tables_read=False))
paths=[p.as_posix() for root in [raw,der,out] for p in root.iterdir() if p.is_file()];dump(Path('data/metadata/E740_source_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),before_static_body_review=True,bindings={q:sha(q) for q in paths}));print([(r['member'],r['bytes'],r['lines']) for r in receipts])

from pathlib import Path
import sys,ast,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP014_io as io
from tools.OP014_builder import source_metadata
from tools.E1096_runtime import records,Trace,normalized,forbidden
assert io.preserved();source_metadata();assert not io.local(io.DEST).exists();root=io.BASE+'/owned_binary';io.local(root).mkdir(parents=True,exist_ok=False);io.local(root+'/.gitattributes').open('x',encoding='ascii').write('common_ascii.txt -text -diff -whitespace\n');path=root+'/common_ascii.txt';io.local(path).open('xb').write(b'OP014 OWNED PREPARATION BINARY\nCRLF\r\nEND OWNED\n');io.write(root+'/intent.json',dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path)))
for suffix,fn in [('freeze','freeze'),('launch','launch'),('local_prepare','actual'),('reading_prepare','prepare'),('reading_return','record')]:
    text="from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.OP014_lifecycle import "+fn+'\n'+fn+'()\n';ast.parse(text);io.local('tools/run_OP014_'+suffix+'_OP.py').open('x',encoding='utf8',newline='\n').write(text)
reg=io.read('data/metadata/OP014_preregistration.json');paths=set(reg['bindings'])|{'data/metadata/OP014_preregistration.json','tools/E1096_runtime.py','tools/E1096_technical_preservation.py','tools/E1095_technical_preservation.py','tools/E1092_partial_preservation.py','tools/E1086_partial_preservation.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py','tools/console_ascii_bytes_v1.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
for folder,pat in [('tools','*OP014*'),('data/metadata','OP014*'),('experiments','OP014*'),(root,'*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pat) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
names=set()
for p in sorted(paths):
    io.permitted(p)
    if p.endswith('.py'):
        tree=ast.parse(io.local(p).read_text())
        for n in ast.walk(tree):
            imports=[a.name for a in n.names] if isinstance(n,ast.Import) else [n.module] if isinstance(n,ast.ImportFrom) and n.module else []
            for name in imports:
                top=name.split('.')[0]
                if top in ['tools','src']:continue
                assert top not in ['fitz','pypdf','pymupdf'] and top in sys.stdlib_module_names;names.add(name)
old=io.read('data/metadata/E1100_stage_profile_v1.json')['profile'];mapping={r['path']:r['sha256'] for r in old['runtime_records']};trace=Trace();origins=[]
for name in sorted(names):
    m=importlib.import_module(name);origin=getattr(m.__spec__,'origin',None);file=getattr(m,'__file__',None);row=dict(module=name,origin=origin,file=None)
    if file is not None:
        p=normalized(file);assert not forbidden(p);h=trace.digest(p,'DIRECT_DECLARATION_DEFINITION')
        if p in mapping:assert mapping[p]==h
        else:mapping[p]=h
        row.update(file=p,SHA256=h)
    else:assert origin in ['built-in','frozen']
    origins.append(row)
runtime=[dict(path=p,sha256=h) for p,h in sorted(mapping.items())];records(runtime);assert all(mapping[r['path']]==r['sha256'] for r in old['runtime_records']);mp='data/metadata/OP014_module_origins_v1.json';io.write(mp,dict(utc=io.now(),module_origins=origins,definition_digest_trace=trace.events,prior50retained=True,total_runtime_files=len(runtime),direct_declarations_not_all_transitive_OS=True,no_reference_image_or_PDF_access=True));paths.add(mp)
bindings=[dict(path=io.local(p).as_posix(),sha256=io.sha(p)) for p in sorted(paths,key=lambda p:io.local(p).as_posix())];records(bindings);profile=dict(schema=1,roles=old['roles'],interpreter=old['interpreter'],inherited_records=old['inherited_records'],runtime_records=runtime,binding_records=bindings);io.write(io.PROFILE,dict(utc=io.now(),profile=profile,preparation_only=True,no_reference_image_binding_or_access=True));paths.add(io.PROFILE);io.write(io.OWNED,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},before_owned_tests=True,real_collection_unimplemented=True));io.storage();print('OP014 complete local-only definition created;',len(runtime),'selected runtime files; source image/real study/humans0.')

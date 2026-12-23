from pathlib import Path
import sys,ast,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1100_io as io
from tools.E1096_runtime import records,Trace,normalized,forbidden
io.original();reg=io.read(io.REG);assert io.verify_map(reg['bindings']);old=io.read('data/metadata/E1099_stage_profile_v2.json')['profile'];records(old['runtime_records']);root=io.BASE+'/qualification/binary_window_v1';io.local(root).mkdir(parents=True,exist_ok=False);io.local(root+'/.gitattributes').open('x',encoding='ascii').write('common_ascii.txt -text -diff -whitespace\n');p=root+'/common_ascii.txt';io.local(p).open('xb').write(b'E1100 OWNED DOI IDENTITY BINARY\nASCII exact\r\n\nEND OWNED E1100\n');io.write(root+'/intent.json',dict(utc=io.now(),path=p,bytes=io.local(p).stat().st_size,SHA256=io.sha(p),once=True,owned=True))
paths=set(reg['bindings'])|{io.REG,'tools/E1096_runtime.py','tools/E1096_technical_preservation.py','tools/E1095_technical_preservation.py','tools/E1092_partial_preservation.py','tools/E1086_partial_preservation.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1083_assessment.py','tools/console_ascii_bytes_v1.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/research_checkpoint_helpers.py','tools/run_positional_inventory.py','tools/project_stream_hash_OP.py','src/corpus/atomic_units.py','src/corpus/ivtff.py','src/statistics/spacing.py','src/statistics/positional_inventory.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
for folder,pat in [('tools','*E1100*'),('data/metadata','E1100*'),('experiments','E1100*'),(root,'*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pat) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
names=set();declarations=[]
for p in sorted(paths):
    if not p.endswith('.py'):continue
    tree=ast.parse(io.local(p).read_text())
    for node in ast.walk(tree):
        imports=[x.name for x in node.names] if isinstance(node,ast.Import) else [node.module] if isinstance(node,ast.ImportFrom) and node.module else []
        for name in imports:
            top=name.split('.')[0]
            if top in ['tools','src']:continue
            assert top not in ['fitz','pypdf','pymupdf'] and top in sys.stdlib_module_names,(p,name)
            names.add(name);declarations.append(dict(project_file=p,module=name))
mapping={r['path']:r['sha256'] for r in old['runtime_records']};trace=Trace();origins=[]
for name in sorted(names):
    m=importlib.import_module(name);origin=getattr(m.__spec__,'origin',None);file=getattr(m,'__file__',None);row=dict(module=name,spec_origin=origin,file=None,interpretation='BUILTIN_OR_FROZEN_SELECTED_INTERPRETER_DLL' if origin in ['built-in','frozen'] else 'DECLARED_MODULE_FILE')
    if file is not None:
        path=normalized(file);assert not forbidden(path);h=trace.digest(path,'EXPLICIT_STDLIB_DEFINITION')
        if path in mapping:assert mapping[path]==h,'Do not silently replace inherited runtime'
        else:mapping[path]=h
        row.update(file=path,SHA256=h)
    else:assert origin in ['built-in','frozen']
    origins.append(row)
runtime=[dict(path=p,sha256=h) for p,h in sorted(mapping.items())];records(runtime);assert all(mapping[r['path']]==r['sha256'] for r in old['runtime_records'])
mp='data/metadata/E1100_explicit_stdlib_origins_v1.json';io.write(mp,dict(utc=io.now(),scope='DIRECT_DECLARATIONS_OF_SELECTED_PROJECT_FILES_NOT_ALL_TRANSITIVE_IMPORTS_OR_OS',declarations=declarations,module_origins=origins,definition_digest_trace=trace.events,all41_prior_selected_records_unchanged=True,total_selected_runtime_records=len(runtime),no_project_module_or_PDF_import=True,source_calls=0));paths.add(mp)
bindings=[dict(path=io.local(p).as_posix(),sha256=io.sha(p)) for p in sorted(paths,key=lambda p:io.local(p).as_posix())];records(bindings);profile=dict(schema=1,roles=old['roles'],interpreter=old['interpreter'],inherited_records=old['inherited_records'],runtime_records=runtime,binding_records=bindings)
io.write(io.PROFILE,dict(utc=io.now(),profile=profile,all41_prior_records_unchanged=True,explicit_stdlib_origin_map=mp,explicit_stdlib_origin_map_SHA256=io.sha(mp),selected_direct_declarations_not_transitive_or_OS_attestation=True));paths.add(io.PROFILE);io.write(io.OWNED,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},source_calls=0,launchers_capture_dependencies_before_bindings=True));io.storage();print('E1100 prior41 plus explicitselectedstdlib origins defined:',len(runtime),'runtimefiles;',len(origins),'module origins; no source/PDF/project-module imports.')

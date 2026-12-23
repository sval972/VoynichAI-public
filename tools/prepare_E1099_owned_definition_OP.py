from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1099_io as io
from tools.E1096_runtime import records
io.original();reg=io.read(io.REG);assert io.verify_map(reg['bindings']);root=io.BASE+'/qualification/binary_window';io.local(root).mkdir(parents=True,exist_ok=False);io.local(root+'/.gitattributes').open('x',encoding='ascii').write('common_ascii.txt -text -diff -whitespace\n');p=root+'/common_ascii.txt';raw=b'E1099 OWNED BINARY WRAPPER\nASCII exact line\r\n\nEND OWNED E1099\n';io.local(p).open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=p,bytes=len(raw),SHA256=io.sha(p),once=True,owned=True))
runtime=io.read('data/metadata/E1098_stage_profile.json')['profile'];records(runtime['runtime_records']);paths=set(reg['bindings'])|{io.REG,'tools/E1096_runtime.py','tools/E1096_technical_preservation.py','tools/E1095_technical_preservation.py','tools/E1092_partial_preservation.py','tools/E1086_partial_preservation.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E1083_assessment.py','tools/console_ascii_bytes_v1.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'}
for folder,pat in [('tools','*E1099*'),('data/metadata','E1099*'),('experiments','E1099*'),(root,'*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pat) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
bindings=[dict(path=io.local(p).as_posix(),sha256=io.sha(p)) for p in sorted(paths,key=lambda p:io.local(p).as_posix())];records(bindings);profile=dict(schema=1,roles=runtime['roles'],interpreter=runtime['interpreter'],inherited_records=runtime['inherited_records'],runtime_records=runtime['runtime_records'],binding_records=bindings)
io.write(io.PROFILE,dict(utc=io.now(),profile=profile,all35_runtime_records_retained=True,local_ordinary_JSON_stage_only=True,no_PDF_capsule=True));paths.add(io.PROFILE);io.write(io.OWNED,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},source_calls=0,actual_launchers_and_capture_defined_before_bindings=True))
print('E1099 relevantstage profile/fullcode/binaryfixture/capture plans defined before owned tests; no source.')

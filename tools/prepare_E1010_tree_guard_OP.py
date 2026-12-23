from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg=read('data/metadata/E1010_tree_cleanup_preregistration.json');old='tools/run_with_storage_base_guard_v4.py';assert sha(old)==reg['old_guard_SHA256'];t=(R/old).read_text()
t=t.replace('"""Actual-base guard v4: explicitly bind native Windows Diagnostics module."""','"""Storage guard v5: preserve v4 monitoring and terminate owned descendant trees."""')
t=t.replace('import sys,subprocess,time,json,os','import sys,subprocess,time,json,os,re,hashlib\nsys.path.insert(0,str(Path.cwd()))\nfrom tools.E1010_process_tree import stop_tree')
t=t.replace("simulated=float(sys.argv[3]) if len(sys.argv)==4 else None","assert re.fullmatch('OP_[A-Za-z0-9_]+',tag)\n    simulated=float(sys.argv[3]) if len(sys.argv)==4 else None")
t=t.replace("assert script.as_posix()=='tools/storage_guard_runtime_probe_OP002.py' and tag.startswith('OP002_probe_') and 0<simulated<=10","assert script.as_posix()=='tools/E1010_tree_guard_probe.py' and tag.startswith('OP_E1010_tree_probe_') and 0<simulated<=10")
anchor="runtime=Path(sys._base_executable);"
replacement="""if script.as_posix()!='tools/E1010_tree_guard_probe.py':
        qualified=json.loads((ROOT/'data/metadata/E1010_tree_cleanup_qualification.json').read_text(encoding='utf8'));assert qualified['status']=='PASS'
        for name,digest in qualified['bindings'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
        assert hashlib.sha256(Path(qualified['cleanup_executable']).read_bytes()).hexdigest()==qualified['cleanup_executable_SHA256']
    runtime=Path(sys._base_executable);"""
assert anchor in t;t=t.replace(anchor,replacement,1)
anchor="        try:\n            while worker.poll() is None:"
replacement="""        cleanup_result=None
        def stop_owned():
            nonlocal cleanup_result
            if cleanup_result is not None:return cleanup_result
            cleanup_result={'status':'ATTEMPT_STARTED','root_pid':worker.pid}
            try:cleanup_result=stop_tree(worker,O/(tag+'_tree_cleanup'))
            except BaseException as error:
                cleanup_result={'status':'NOT_CERTIFIED','root_pid':worker.pid,'exception_type':type(error).__name__}
                raise
            return cleanup_result
        try:
            while worker.poll() is None:"""
assert anchor in t;t=t.replace(anchor,replacement,1).replace('worker.terminate();break','stop_owned();break').replace('worker.terminate();worker.wait(timeout=20)','stop_owned();worker.wait(timeout=20)')
t=t.replace("        record.write_text(json.dumps(r,indent=2)","        r['owned_tree_cleanup']=cleanup_result\n        record.write_text(json.dumps(r,indent=2)")
ast.parse(t);new='tools/run_with_storage_base_guard_v5_tree.py';(R/new).open('x',encoding='utf8',newline='\n').write(t)
write('data/metadata/E1010_tree_guard_preparation.json',dict(utc=now(),original_guard_SHA256=sha(old),new_guard_SHA256=sha(new),original_guard_unchanged=True,changes=['owned descendant-tree cleanup instead of root-only termination','exclusive one-attempt cleanup receipt','qualification-only fixed synthetic stop probe','nonprobe execution requires completed immutable lifecycle qualification and cleanup runtime identity'],no_actual_source_execution=True))
print('Prospective managed-tree storage guard prepared; original v4 preserved.')

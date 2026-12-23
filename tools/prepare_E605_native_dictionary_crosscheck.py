from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,io,unittest,ctypes
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.original_model_questions import pack_original_questions
from src.statistics.dictionary_dag_code_decision import _local_z3
from src.statistics.finite_dictionary_dag import compile_dictionary
p=load('data/metadata/E605_preregistration.json');verify_bindings(p['bindings']);assert load('results/E604/retention_validation.json')['all_complete'];verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E605/v1');out.mkdir(parents=True,exist_ok=False)
stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_original_model_questions','tests.test_dictionary_dag_code_decision']);r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==19
z3=_local_z3();root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';address=ctypes.cast(z3.z3core.Z3_get_version.__defaults__[0].f,ctypes.c_void_p).value;assert address;get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL;handle=wintypes.HMODULE();assert get_handle(6,ctypes.c_void_p(address),ctypes.byref(handle));get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD;buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0;native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve());dump(out/'runtime_provenance.json',dict(version=z3.get_version_string(),module_path=Path(z3.__file__).relative_to(root).as_posix(),native_path=native.relative_to(root).as_posix(),native_sha256=sha(native),function_pointer_OS_module_resolution=True,all_installed_files_freshly_verified=True))
cases=[];answers=[]
for eid in ['E601','E602']:
    with gzip.open('results/'+eid+'/v1/cases.jsonl.gz','rt',encoding='utf8') as f:cases.extend(dict(json.loads(line),origin_experiment=eid) for line in f)
    with gzip.open('results/'+eid+'/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz','rt',encoding='utf8') as f:
        for line in f:
            row=json.loads(line);answers.append(dict(experiment=eid,target_id=row['target_id'],status=row['status'] if eid=='E601' else row['fresh_status']))
pack=pack_original_questions(cases);assert pack['origin_references']==538 and len(pack['models'])==272 and len(pack['questions'])==512;dump(out/'models.json',pack['models']);savegz(out/'questions.jsonl.gz',pack['questions']);dump(out/'prior_answers_AUDIT_ONLY.json',answers);lex=load('results/E590/v1/lexica.json');graphs={view:compile_dictionary(s['plaintext_words'],p['max_trie_nodes']) for view,s in lex.items()};assert len(graphs)==4 and all(g['status']=='COMPLETE' for g in graphs.values());dump(out/'dictionary_graphs.json',graphs)
paths=[s.as_posix() for s in out.iterdir() if s.is_file()];target=Path('data/metadata/E605_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_original_alphabet_native_solver=True,bindings={s:sha(s) for s in paths},questions=512,models=272,origin_refs=538,fixtures=19));print(dict(questions=512,models=272,refs=538,fixtures=19))

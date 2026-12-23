from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,ctypes,itertools,math,time
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.dictionary_dag_code_decision import _local_z3
from src.statistics.length_two_unique_code import decide_length_two
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
p=load('data/metadata/E606_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E606/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_unique_dictionary_dag_decision','tests.test_dictionary_dag_code_decision']);r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==22
z3=_local_z3();root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';address=ctypes.cast(z3.z3core.Z3_get_version.__defaults__[0].f,ctypes.c_void_p).value;get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL;handle=wintypes.HMODULE();assert get_handle(6,ctypes.c_void_p(address),ctypes.byref(handle));get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD;buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0;native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve());dump(out/'runtime_provenance.json',dict(version=z3.get_version_string(),module_path=Path(z3.__file__).relative_to(root).as_posix(),native_path=native.relative_to(root).as_posix(),native_sha256=sha(native),function_pointer_OS_module_resolution=True,all_installed_files_freshly_verified=True))
criterion=[];small=[''.join(v) for n in [1,2] for v in itertools.product('abc',repeat=n)];large=[''.join(v) for n in [1,2] for v in itertools.product('abcde',repeat=n)]
for family in ['TERNARY_ALL','FIVE_ATOM_THREE_CODES']:
    choices=([small[i] for i in range(12) if mask>>i&1] for mask in range(1,4096)) if family=='TERNARY_ALL' else itertools.combinations(large,3)
    for values in choices:
        values=list(values);r=decide_length_two(values);a=remainder_decision(values);b=product_decide(values);assert a['status']==b['status']=='COMPLETE' and r['uniquely_decodable']==a['uniquely_decodable']==b['uniquely_decodable'];criterion.append(dict(family=family,codewords=values,graph_result=r,SP_UD=a['uniquely_decodable'],product_UD=b['uniquely_decodable']))
assert len(criterion)==8155;savegz(out/'criterion_matrix.jsonl.gz',criterion);models=[]
for m in load('results/E598/v1/models.json'):
    s=dict(m['spec']);alphabet=list(s['atom_alphabet']);i=0
    while len(alphabet)<5:
        c=chr(0xe500+i);i+=1
        if c not in alphabet:alphabet.append(c)
    s['atom_alphabet']=alphabet;observed={c for g in s['observed_option_groups'] for raw in g for c in raw};assert len(set(alphabet)-observed)>=len(s['unit_inventory'])==3 and sum(len(alphabet)**n for n in [1,2])==30;models.append(dict(model_id=m['model_id'],mode=m['mode'],profile=m['profile'],spec=s,constructed_original_domain=30))
dump(out/'models.json',models);paths=[s.as_posix() for s in out.iterdir() if s.is_file()]+['results/E598/v1/queries.jsonl.gz'];target=Path('data/metadata/E606_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_formal_UD_decision_matrix=True,bindings={s:sha(s) for s in paths},models=8696,questions=279885,fixtures=22,criterion_codebooks=8155,full_keys_per_model=24360));print(dict(models=8696,questions=279885,fixtures=22,criterion_codebooks=8155))

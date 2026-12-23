from pathlib import Path
from datetime import datetime,timezone
import sys,io,unittest,shutil,ctypes
from ctypes import wintypes
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.dictionary_dag_code_decision import _local_z3
p=load('data/metadata/E607_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('results/E582/v1/installed_files.json'));out=Path('results/E607/v1');out.mkdir(parents=True,exist_ok=False);generated=out/'generated';generated.mkdir();stream=io.StringIO();suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(n) for n in ['tests.test_compact_dictionary_dag_decision','tests.test_unique_dictionary_dag_decision','tests.test_dictionary_dag_code_decision']);r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==30
z3=_local_z3();root=Path.cwd().resolve();target=root/'environments/E582_z3_5_1_0/site-packages';address=ctypes.cast(z3.z3core.Z3_get_version.__defaults__[0].f,ctypes.c_void_p).value;get_handle=ctypes.windll.kernel32.GetModuleHandleExW;get_handle.argtypes=[wintypes.DWORD,ctypes.c_void_p,ctypes.POINTER(wintypes.HMODULE)];get_handle.restype=wintypes.BOOL;handle=wintypes.HMODULE();assert get_handle(6,ctypes.c_void_p(address),ctypes.byref(handle));get_name=ctypes.windll.kernel32.GetModuleFileNameW;get_name.argtypes=[wintypes.HMODULE,wintypes.LPWSTR,wintypes.DWORD];get_name.restype=wintypes.DWORD;buffer=ctypes.create_unicode_buffer(32768);assert get_name(handle,buffer,32768)>0;native=Path(buffer.value).resolve();assert native.is_relative_to(target.resolve());dump(out/'runtime_provenance.json',dict(version=z3.get_version_string(),module_path=Path(z3.__file__).relative_to(root).as_posix(),native_path=native.relative_to(root).as_posix(),native_sha256=sha(native),function_pointer_OS_module_resolution=True,all_installed_files_freshly_verified=True))
receipts=[]
for phase,eid,stem in [('BASE','E604','dictionary_product'),('UD','E606','formal_ud_dictionary')]:
    destination=out/phase;destination.mkdir();shutil.copyfile(out/'fixtures.stderr.txt',destination/'fixtures.stderr.txt');shutil.copyfile(out/'runtime_provenance.json',destination/'runtime_provenance.json')
    if phase=='UD':
        for name in ['models.json','criterion_matrix.jsonl.gz']:shutil.copyfile('results/E606/v1/'+name,destination/name)
    for action in ['run','verify']:
        original=Path('tools')/(action+'_'+eid+'_'+stem+('_v2' if phase=='UD' and action=='verify' else '')+'.py');text=original.read_text(encoding='utf8');replacements=[]
        for suffix in ['preregistration','input_freeze','output_freeze']:
            a='data/metadata/'+eid+'_'+suffix+'.json';b='data/metadata/E607_'+suffix+'.json'
            if a in text:replacements.append((a,b));text=text.replace(a,b)
        a='results/'+eid+'/v1';b='results/E607/v1/'+phase;assert a in text;text=text.replace(a,b);replacements.append((a,b))
        old_preparation='E604_DICTIONARY_PRODUCT_PREPARATION' if phase=='BASE' else 'E606_FORMAL_UD_INPUT_AND_CRITERION_PREPARATION';old_execution='E604_DICTIONARY_PRODUCT_QUALIFICATION_MATRIX' if phase=='BASE' else 'E606_FORMAL_UD_DICTIONARY_MATRIX'
        for a,b in [(old_preparation,'E607_COMPACT_INPUT_PREPARATION'),(old_execution,'E607_COMPACT_DUAL_MATRIX')]:
            if a in text:text=text.replace(a,b);replacements.append((a,b))
        if action=='run':
            a='from src.statistics.dictionary_dag_code_decision import DictionaryDAGModel' if phase=='BASE' else 'from src.statistics.unique_dictionary_dag_decision import UniqueDictionaryDAGModel';b='from src.statistics.compact_dictionary_dag_decision import CompactDictionaryDAGModel as DictionaryDAGModel' if phase=='BASE' else 'from src.statistics.compact_dictionary_dag_decision import CompactUniqueDictionaryDAGModel as UniqueDictionaryDAGModel';assert a in text;text=text.replace(a,b);replacements.append((a,b))
        else:
            a='Ran 12 tests' if phase=='BASE' else 'Ran 22 tests';b='Ran 30 tests';assert a in text;text=text.replace(a,b);replacements.append((a,b))
        path=generated/(action+'_'+phase+'.py');path.write_text(text,encoding='utf8');receipts.append(dict(source=original.as_posix(),source_sha256=sha(original),generated=path.as_posix(),generated_sha256=sha(path),literal_replacements=replacements))
dump(out/'source_derivation_receipts.json',receipts);paths=[s.as_posix() for s in out.rglob('*') if s.is_file()]+['results/E598/v1/models.json','results/E598/v1/queries.jsonl.gz'];target=Path('data/metadata/E607_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_compact_dual_matrix=True,bindings={s:sha(s) for s in paths},questions=559770,fixtures=30));print(dict(questions=559770,fixtures=30,generated_scripts=4))

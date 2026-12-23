from pathlib import Path
import sys,json,gzip,hashlib,copy
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E875_io as io,E875_reference as q
from tools.E875_reader import text
from tools.E875_admission import evaluate
from tools.E875_runtime import fixed_path
OUT=io.BASE+'/qualification/release_contracts';io.local(OUT).mkdir(parents=True);cases=[]
# Algorithms-v1's label wrong_compressed actually exercised a wrong PLAIN hash.
# Preserve that original case and add an explicit compressed-hash refusal here.
raw=gzip.compress(b'SYNTHETIC\n',mtime=0)
try:q.asset_table(raw,'0'*64,hashlib.sha256(b'SYNTHETIC\n').hexdigest())
except ValueError:cases.append('explicit_wrong_compressed_SHA_refused_before_expansion')
else:raise AssertionError('compressed SHA')
a=io.read(io.BASE+'/qualification/stages/good/run/producer.json');b=io.read(io.BASE+'/qualification/stages/good/run/reference.json');inputs=io.read(io.BASE+'/qualification/stages/good/inputs.json')['inputs'];evaluation=evaluate(a['value'],b['value'],inputs['reg'],inputs['inventory']);assert evaluation['positive'];audit=dict(P0='PASS_SCOPED_PROVENANCE',P1='PINNED_IMPORTS_ASCII_TOKENIZER_AND_SYNTHETIC_SERIALIZATION_PASS',P2='SELECTED_RUNTIME_PROBES_ONLY_NOT_FULL_MODEL_READY',P3='NO_REAL_WEIGHTS_MODEL_SOURCE_IMAGES_OR_NATIVE',prediction_all_gates_pass=True,evaluation=evaluation,producer_record=a,reference_record=b);s=text(audit);assert s.isascii() and len(s)<14000;cases.append('full_11_primary_31_metadata_summary_bounded')
bad=copy.deepcopy(audit);bad['producer_record']['value']['diagnostic']={'type':'SYNTHETIC_CAP','message':'X'*15000}
try:text(bad)
except ValueError:cases.append('summary_cap_refused')
else:raise AssertionError('cap')
for label,alter in [('unknown_origin_kind',lambda p:p['loaded_module_files'].__setitem__(0,{**p['loaded_module_files'][0],'kind':'SYNTHETIC_UNKNOWN_KIND'})),('missing_module_rows',lambda p:p.__setitem__('loaded_module_files',[])),('changed_primary_SHA',lambda p:p['primary_imports'][0].__setitem__('SHA256','0'*64)),('nonempty_source_cache',lambda p:p.__setitem__('source_cache_pyc_count',1)),('missing_isolation',lambda p:p.__setitem__('isolated_no_site_no_bytecode',False))]:
 p=copy.deepcopy(a['value']);alter(p);assert not evaluate(p,b['value'],inputs['reg'],inputs['inventory'])['positive'];cases.append(label)
sites=inputs['reg']['ordered_canonical_sites'];saved=list(sys.path)
try:
 sys.path[:]=[str(io.R),sites[2],sites[0],str(Path(sys.base_prefix)/'Lib')];fixed_path(sites);assert sys.path[-4:]==sites and len([p for p in sys.path if p in sites])==4;cases.append('fixed_site_order_deduplicates_initial_known_sites')
 sys.path.append(str(io.local(OUT+'/UNADMITTED/site-packages')))
 try:fixed_path(sites)
 except ValueError:cases.append('unexpected_initial_site_refused')
 else:raise AssertionError('unadmitted site')
finally:sys.path[:]=saved
assert not any(n in sys.modules for n in ['torch','torchvision','open_clip','timm','numpy','PIL','safetensors','sentencepiece']) and not io.local(io.BASE+'/run').exists() and not (io.R/'cache/E875').exists()
io.write(io.BASE+'/qualification_release_contracts.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,algorithms_v1_wrong_compressed_label_was_plain_hash_control_not_rewritten=True,explicit_compressed_hash_control_added=True,no_actual_target_imports_or_BPE_asset=True));print(json.dumps(dict(status='PASS',cases=len(cases))))

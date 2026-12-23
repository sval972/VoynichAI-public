from pathlib import Path
from fractions import Fraction as F
from itertools import product
from datetime import datetime,timezone
import sys,time,platform,unittest,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E317_template_certificate_audit import audit_template_search
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_template_bound_word_mode import ExactTemplateBoundWordMode as Mode
from src.statistics.literal_map_output_view import LiteralMapOutputView as View
T=time.perf_counter();R=Path('results/E319/v1');reg=load('data/metadata/E319_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E319_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()));f=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_E319_literal_map_output_view.py'));assert f.wasSuccessful() and f.testsRun==12;dump(R/'fixtures.json',dict(tests=12,failures=0,errors=0,pass_=True))
old=readgz('results/E317/v1/case_records.jsonl.gz');maps=({'a':'a','b':'b'},{'a':'b','b':'a'},{'a':'x','b':'b'},{'a':'α','b':'ב'});refs={i:SourceReference(wc) for i,wc in enumerate(SOURCES)};models={};records=[];terms=paths=0
for index,((si,ci,obs),before) in enumerate(zip(COMPARISONS,old)):
 ref=refs[si];c=CHANNELS[ci];N=c['bound']*len(obs)
 if (si,ci) not in models:models[si,ci]=Mode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],c['bound'],c['rules'],c['weights'],c['background'])
 a=encode(models[si,ci].analyze_bounded_word_mode(obs));assert a['complete'] and all(a[k]==before['analysis'][k] for k in ('mode','supported','winning_joint_mass'));certificate=audit_template_search(SOURCES[si],c,obs,a,ref,False);canonical=[]
 for n in range(N+1):
  for letters in product(ref.A,repeat=n):
   word=''.join(letters);stats=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);canonical.append((word,ref.prior(word),stats))
 views=[]
 for mi,sigma in enumerate(maps):
  view=View(ref.A,sigma);raw=view.restore(obs);units=tuple(view.restore(u) for u in c['units']);rules=tuple((s,view.restore(u)) for s,u in c['rules']);assert view.canonicalize(raw)==obs and view.canonical_channel(units,rules)==(tuple(c['units']),tuple(c['rules']));digest=hashlib.sha256();Z=F();positive=[];localpaths=0
  for word,pi,expected in canonical:
   stats=matched_mapped_paths(word,raw,units,c['bound'],rules,c['background'],c['weights'],sigma);assert stats==expected;digest.update(json.dumps(encode(dict(word=word,stats=stats)),sort_keys=True,separators=(',',':')).encode('utf-8'));joint=pi*stats['mass'];Z+=joint
   if joint:positive.append((joint,word))
   terms+=1;paths+=stats['paths'];localpaths+=stats['paths']
  best=min(positive,key=lambda pair:(-pair[0],pair[1])) if positive else (F(),None);assert best==(F(*a['winning_joint_mass']),a['mode']) and a['supported']==bool(Z);views.append(dict(map_index=mi,provenance=view.provenance(),raw_observation=raw,raw_units=units,raw_rules=rules,canonical_observation=obs,exact_evidence=Z,winning_joint_mass=best[0],mode=best[1],supported=bool(Z),original_word_terms=len(canonical),labelled_paths=localpaths,full_path_stats_sha256=digest.hexdigest()))
 records.append(dict(index=index,source=si,channel=ci,analysis=a,certificate=certificate,views=encode(views)))
 if (index+1)%64==0:savegz(R/'case_progress.jsonl.gz',records);dump(R/'progress.json',dict(canonical_cases=len(records),mapped_cases=len(records)*4,terms=terms,seconds=time.perf_counter()-T))
 if time.perf_counter()-T>900:raise RuntimeError('registered qualification budget; checkpoint retained')
assert len(records)==692 and terms==280192 and paths==33248;savegz(R/'case_records.jsonl.gz',records);savegz(R/'case_progress.jsonl.gz',records);elapsed=time.perf_counter()-T;mem=memory();pred=dict(all2768_mapped_modes_and_exact_evidence_agree=True,all280192_raw_fullpath_stats_33248_paths_exact=True,all12_fixtures_permutation_source_tie_provenance_valid=True,operational_900seconds_peak1GiB=elapsed<=900 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),canonical_cases=692,mapped_cases=2768,original_word_terms=terms,labelled_paths=paths,scientific_fixtures=12,seconds=elapsed,memory=mem,no_hidden_key_recovery_or_native_claim=True));print(load(R/'summary.json'))

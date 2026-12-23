from pathlib import Path
from fractions import Fraction as F
from itertools import product
from datetime import datetime,timezone
import sys,time,platform,unittest,importlib.util
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz,readgz
from tools.E269_control_spec import encode
from tools.E295_control_spec import SOURCES,ALPHA,CHANNELS,COMPARISONS
from tools.E295_forward_reference import matched_paths
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E317_template_bound_reference import enumerate_templates,template_key,ConstrainedReference,merge_prefix,denominator_lower,word_template_mass
from tools.E317_template_certificate_audit import audit_template_search
from tools.E282_process_memory import memory
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.exact_writing_bound_word_mode import ExactWritingBoundWordMode
from src.statistics.exact_template_bound_word_mode import ExactTemplateBoundWordMode as Mode
T=time.perf_counter();R=Path('results/E317/v1');reg=load('data/metadata/E317_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert not R.exists() and platform.python_version()==reg['python'];R.mkdir(parents=True);dump(R/'execution_binding.json',dict(registration_sha256=sha('data/metadata/E317_preregistration.json'),started_utc=datetime.now(timezone.utc).isoformat()))
spec=importlib.util.spec_from_file_location('E317_core_fixtures',Path('tests/test_exact_bounded_word_mode.py'));core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core);core.Mode=Mode;suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(core),unittest.defaultTestLoader.discover('tests',pattern='test_E317_template_bound.py')]);f=unittest.TextTestRunner(verbosity=1).run(suite);assert f.wasSuccessful() and f.testsRun==24;dump(R/'fixtures.json',dict(tests=24,failures=len(f.failures),errors=len(f.errors),pass_=True))
old=readgz('results/E314/v1/case_records.jsonl.gz');refs={si:SourceReference(wc) for si,wc in enumerate(SOURCES)};constraints={si:ConstrainedReference(ref) for si,ref in refs.items()};models={};records=[];proofs=[];checked={};terms=paths=prefixchecks=maskchecks=templatecount=searchbounds=0
for index,((si,ci,obs),before) in enumerate(zip(COMPARISONS,old)):
 ref=refs[si];c=CHANNELS[ci];N=c['bound']*len(obs)
 if (si,ci) not in models:models[si,ci]=Mode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],c['bound'],c['rules'],c['weights'],c['background'])
 d=models[si,ci];d._ensure_kernels(N);templates=d._templates_for(obs);expected=enumerate_templates(ref.A,c,obs);assert len(templates)==len(expected) and {template_key(t) for t in templates}=={template_key(t) for t in expected};templatecount+=len(templates);bounded=[tuple(max(d.maxima[k][g][0] for k in range(t+1)) for g in range(len(d.group_representatives))) for t in range(N+1)];cache={};rows=[];bounds={}
 for n in range(N+1):
  for chars in product(ref.A,repeat=n):
   word=''.join(chars);pm,ctx=ref.prefix(word);first=ExactWritingBoundWordMode._writing_bound(d,word,ctx,pm,N,obs,bounded,cache);full=d._template_word_upper(word,ctx,pm,N,obs);new=d._writing_bound(word,ctx,pm,N,obs,bounded,cache);assert new==min(first,full) and 0<=new<=first;bounds[word]=new
   for t in templates:
    merged=merge_prefix(t,word)
    if merged is None:continue
    pattern=merged[len(word):];key=si,ctx,pattern
    if key not in checked:
     ex=constraints[si].exhaustive(ctx,pattern);assert constraints[si].maximum(ref.groups[ctx],pattern)==ex;checked[key]=ex
    assert d._constrained_source_max(d.context_groups[ctx],pattern)==checked[key]
   pi=ref.prior(word);forward=matched_paths(word,obs,c['units'],c['bound'],c['rules'],c['background'],c['weights']);q=forward['mass'];qt,pt=word_template_mass(word,expected,c);assert (q,forward['paths'])==(qt,pt);rows.append(dict(word=word,first_action_bound=first,template_sum_upper=full,combined_bound=new,source_prior=pi,channel_probability=q,joint_mass=pi*q));terms+=1;paths+=pt
   for t in expected:
    if len(t['pattern'])!=len(word) or any(s is not None and s!=w for s,w in zip(t['pattern'],word)):continue
    for k in range(len(word)+1):
     merged=merge_prefix(t,word[:k]);den,masks=denominator_lower(c,merged,t['starts'])
     for at,mask in zip(t['starts'],masks):assert set(mask)<=set(ri for ri,(s,u) in enumerate(c['rules']) if word.startswith(s,at));maskchecks+=1
 for row in rows:
  for k in range(len(row['word'])+1):assert row['joint_mass']<=bounds[row['word'][:k]];prefixchecks+=1
 a=encode(d.analyze_bounded_word_mode(obs));assert a['complete'] and a['mode']==before['analysis']['mode'] and a['winning_joint_mass']==before['analysis']['winning_joint_mass'];v=audit_template_search(SOURCES[si],c,obs,a,ref,True);searchbounds+=v['prefix_bound_checks'];records.append(dict(index=index,source=si,channel=ci,observation=obs,analysis=a,audit=v));proofs.append(dict(index=index,templates=encode(templates),rows=encode(rows)))
 if (index+1)%64==0:savegz(R/'case_progress.jsonl.gz',records);savegz(R/'proof_progress.jsonl.gz',proofs);dump(R/'progress.json',dict(cases=len(records),total=692,proof_rows=terms,constraint_checks=len(checked),seconds=time.perf_counter()-T))
 if time.perf_counter()-T>900:raise RuntimeError('registered templatebound qualification cap; partial results retained')
assert len(records)==692 and terms==70048;savegz(R/'case_records.jsonl.gz',records);savegz(R/'case_progress.jsonl.gz',records);savegz(R/'proof_records.jsonl.gz',proofs);savegz(R/'constraint_reference_records.jsonl.gz',encode([dict(source=si,context=ctx,pattern=pattern,maximum=mass) for (si,ctx,pattern),mass in checked.items()]));limits=[]
for si in range(2):
 c=dict(units=('x',),bound=2,rules=(),weights=(),background=F(1,1000));d=Mode(UnicodeEOSWordSource(SOURCES[si],2,ALPHA),c['units'],2);a=encode(d.analyze_bounded_word_mode('xx',max_expansions=1));assert not a['complete'];v=audit_template_search(SOURCES[si],c,'xx',a,refs[si],True);limits.append(dict(source=si,analysis=a,audit=v))
savegz(R/'limit_certificates.jsonl.gz',limits);elapsed=time.perf_counter()-T;mem=memory();pred=dict(all692_global_modes_support_jointmass_exact_E314=True,all70048_template_path_prefix_constraint_and_tree_proofs_valid=True,all24_fixtures_two_searchlimits_and_template_limit_valid=True,operational_900seconds_1GiB=elapsed<=900 and mem['peak_working_set_bytes']<2**30);dump(R/'summary.json',dict(predictions=pred,joint_qualification_pass=all(pred.values()),cases=692,exact_original_terms=terms,labelled_paths=paths,labelled_templates=templatecount,original_prefix_joint_bound_checks=prefixchecks,guaranteed_rule_subset_checks=maskchecks,constrained_source_checks=len(checked),search_prefix_bound_checks=searchbounds,scientific_fixtures=24,deliberate_searchlimits=2,template_cap=10000,template_state_cap=100000,seconds=elapsed,memory=mem,no_corpus_or_native_language_claim=True,template_sum_not_mode_or_evidence=True));print(load(R/'summary.json'))

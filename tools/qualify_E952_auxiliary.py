from pathlib import Path
import sys,copy,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
from tools.E952_ledger_assembly import assemble
from tools.E952_claims_A import check as A
from tools.E952_claims_B import check as B
from tools.E918_controller import pack
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']
root=io.BASE+'/qualification/auxiliary_v1';io.local(root).mkdir(exist_ok=False)
base=io.BASE+'/qualification/full_positive';wa=io.read(base+'/window_audit.json');frames={k:v for k,v in wa['metadata']['frames'].items()};original=io.read(base+'/ledger.json')
decisions={'roles':{}}
for role,row in original['roles'].items():
 c=copy.deepcopy(row);c.pop('role');c.pop('source_window_SHA256')
 for claim in c['claims']:claim.pop('start');claim.pop('end')
 decisions['roles'][role]=c
made=assemble(decisions,frames,original['reading_return_SHA256']);assert made==original and A(made,frames)==B(made,frames)and A(made,frames)['readiness_conjunction']is True
cases=['assembly_matches_independent_owned_ledger'];refusals=[]
def bad(name,d,f=frames):
 try:assemble(d,f,original['reading_return_SHA256'])
 except(ValueError,TypeError,KeyError):refusals.append(name)
 else:raise AssertionError(name)
d=copy.deepcopy(decisions);d['roles']['A']['claims'][0]['literal']='UNSEEN OWNED TEXT';bad('missing_literal',d)
f=copy.deepcopy(frames);f['A']['window']+=' '+decisions['roles']['A']['claims'][0]['literal'];bad('ambiguous_literal',decisions,f)
d=copy.deepcopy(decisions);d['roles'].pop('B');bad('missing_role',d)
d=copy.deepcopy(decisions);d['roles']['A'].pop('unknowns');bad('missing_notes',d)
d=copy.deepcopy(decisions);d['roles']['A']['claims'][0]['start']=0;bad('preselected_span_not_allowed',d)
for total in [25,26]:
 f={};d={'roles':{}}
 for role,n in [('A',13),('B',total-13)]:
  text=' '.join(role+str(i)for i in range(n));f[role]=dict(role=role,window=text,window_UTF8_SHA256=hashlib.sha256(text.encode()).hexdigest())
  d['roles'][role]=dict(assessable=True,claims=[dict(field='OTHER',scope='CURRENT_PAPER_GENERAL',literal=text,interpretation='Owned quote budget case.',confidence='LOW',abstraction='UNKNOWN')],observations=[],inferences=[],unknowns=[],public_native_text_example_observed=False)
 if total==26:bad('assembly_quote26',d,f)
 else:assert A(assemble(d,f,'0'*64),f)['global_literal_words']==25;cases.append('assembly_quote25')
entries=[]
for phase,cfg in [('window',base+'/window_config.json'),('claims',base+'/claim_config.json')]:
 out=root+'/'+phase+'_run';dest=root+'/'+phase+'_final.json'
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/E952_qualification_entry.py',phase,cfg,out,dest],root+'/'+phase+'_controller',60);io.write(root+'/'+phase+'_controller_terminal.json',t)
 assert t['returncode']==0 and t['child_ended']and not t['timeout'];v=io.read(dest);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['all_owned_children_ended']
 assert v['window_ready']if phase=='window'else v['prediction_pass']is True and v['secondary_TRAIN_prediction_pass']is True
 entries.append(dict(phase=phase,final=dest))
for name,code,limit in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('deadline','import time;time.sleep(5)',.1)]:
 t=io.owned([io.WORKER,'-I','-S','-B','-c',code],root+'/'+name,limit);io.write(root+'/'+name+'_terminal.json',t);assert t['child_ended']and(t['timeout']if name=='deadline'else t['returncode']==7 if name=='failure'else t['returncode']==0);cases.append(name)
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',bytes([255]))]:
 try:io.decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
try:pack([('metadata',{}),('metadata',{})])
except ValueError:strict.append('duplicate_final_key')
else:raise AssertionError('pack')
io.write(io.BASE+'/auxiliary_qualification.json',dict(utc=io.now(),status='PASS',assembly_cases=cases,assembly_refusals=refusals,fresh_isolated_controller_entries=entries,strict_refusals=strict,all_owned_children_ended=True,no_actual_source_windows_or_human_reading=True))
lineage='data/metadata/E952_version_lineage.json';assert io.read(lineage)['new_E951_identity_subpremise_does_not_upgrade_combined_prediction']is False
premise=io.read('results/E951/v1/independent_audit.json');assert premise['prediction_pass']is False
io.write('data/metadata/E952_lineage_boolean_erratum.json',dict(utc=io.now(),original_lineage_path=lineage,original_lineage_SHA256=io.sha(lineage),field='new_E951_identity_subpremise_does_not_upgrade_combined_prediction',original_value=False,corrected_value=True,reason='Negated field sign typo in implementation metadata; E952_io actually requires E951 combined prediction False and identity subflags True. Original metadata/code preserved; no scientific rule or source result changed.',E951_original_final_SHA256=io.sha('results/E951/v1/independent_audit.json'),E951_combined_prediction_remains_False=True,actual_source_window_not_constructed=True))
print('E952 ledger assembly/strictJSON/isolated whole-final controllers PASS; lineage-field sign typo preserved with additive correction; no source window.')

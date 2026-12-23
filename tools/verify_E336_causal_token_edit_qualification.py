from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.E269_control_spec import encode
from tools.E336_edit_control_spec import *
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E336/v1');reg=load('data/metadata/E336_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E336_causal_edit_qualification_v1');assert load(R/'fixtures.json')==dict(tests=32,failures=0,errors=0,pass_=True)
priority={'COPY':0,'DELETE':1,'INSERT':2,'SUBSTITUTE':3};alignment_paths=complete_paths=0
def align(previous,target):
 global alignment_paths
 stack=[(0,0,0,())];complete=[]
 while stack:
  i,j,cost,path=stack.pop()
  if i==len(previous) and j==len(target):complete.append((cost,path+(dict(action='STOP',input_position=i,output_position=j,character=None),)));alignment_paths+=1;continue
  choices=[]
  if i<len(previous) and j<len(target) and previous[i]==target[j]:choices.append(('COPY',i+1,j+1,0,target[j]))
  if i<len(previous):choices.append(('DELETE',i+1,j,1,None))
  if j<len(target):choices.append(('INSERT',i,j+1,1,target[j]))
  if i<len(previous) and j<len(target):choices.append(('SUBSTITUTE',i+1,j+1,1,target[j]))
  for action,ni,nj,extra,char in choices:stack.append((ni,nj,cost+extra,path+(dict(action=action,input_position=i,output_position=j,character=char),)))
 best=min(cost for cost,path in complete);optimal=[path for cost,path in complete if cost==best];chosen=min(optimal,key=lambda path:tuple(priority[e['action']] for e in path if e['action']!='STOP'))
 return dict(distance=best,optimal_alignment_count=len(optimal),path=chosen,tie_order=('COPY','DELETE','INSERT','SUBSTITUTE'),forced_full_input_consumption_before_fitting_STOP=True)
def fitted(pairs):
 ac=defaultdict(Counter);ec=defaultdict(Counter);first=defaultdict(Counter);c2=defaultdict(Counter);c1=defaultdict(Counter);c0=defaultdict(Counter);alignments=[];N=0
 for previous,target in pairs:
  r=align(previous,target);alignments.append(dict(previous=previous,target=target,alignment=r))
  for event in r['path']:
   pos='END' if event['input_position']==len(previous) else 'INTERIOR';a=event['action'];ac[pos][a]+=1
   if a in ('INSERT','SUBSTITUTE'):ec[a][event['character']]+=1
  if previous:first[previous[-1]][target[0] if target else '$']+=1
  padded='^^'+target+'$'
  for i in range(2,len(padded)):c2['OTHER',padded[i-2:i]][padded[i]]+=1;c1['OTHER',padded[i-1]][padded[i]]+=1;c0['OTHER'][padded[i]]+=1;N+=1
 return dict(ac=ac,ec=ec,first=first,c2=c2,c1=c1,c0=c0,N=N,alignments=alignments,pairs=pairs)
def ap(m,pos,a):
 allowed=('INSERT','STOP') if pos=='END' else ('COPY','DELETE','SUBSTITUTE','INSERT','STOP');v=m['ac'].get(pos,{});return (v.get(a,0)+ACTION_ALPHA)/(sum(v.values())+len(allowed)*ACTION_ALPHA)
def ep(m,a,c):v=m['ec'].get(a,{});return (v.get(c,0)+EMISSION_ALPHA)/(sum(v.values())+len(ALPHABET)*EMISSION_ALPHA)
def word(m,previous,target,prefix=False):
 global complete_paths
 stack=[(0,0,F(1))];mass=F();states=defaultdict(F)
 while stack:
  i,j,p=stack.pop();pos='END' if i==len(previous) else 'INTERIOR'
  if prefix and j==len(target):mass+=p;states[i]+=p;continue
  if not prefix and j==len(target):mass+=p*ap(m,pos,'STOP');complete_paths+=1
  if i<len(previous):stack.append((i+1,j,p*ap(m,pos,'DELETE')))
  if j<len(target):
   c=target[j];stack.append((i,j+1,p*ap(m,pos,'INSERT')*ep(m,'INSERT',c)))
   if i<len(previous):
    stack.append((i+1,j+1,p*ap(m,pos,'SUBSTITUTE')*ep(m,'SUBSTITUTE',c)))
    if previous[i]==c:stack.append((i+1,j+1,p*ap(m,pos,'COPY')))
 return mass,dict(states)
def emission_row(m,previous,start):
 stack=[(start,F(1))];events=defaultdict(F);stop=F()
 while stack:
  i,p=stack.pop();pos='END' if i==len(previous) else 'INTERIOR';stop+=p*ap(m,pos,'STOP')
  for c in ALPHABET:events[i,c]+=p*ap(m,pos,'INSERT')*ep(m,'INSERT',c)
  if i<len(previous):
   stack.append((i+1,p*ap(m,pos,'DELETE')));events[i+1,previous[i]]+=p*ap(m,pos,'COPY')
   for c in ALPHABET:events[i+1,c]+=p*ap(m,pos,'SUBSTITUTE')*ep(m,'SUBSTITUTE',c)
 return dict(stop=stop,emissions=dict(events))
def source_next(m,context,c):
 v=m['c0']['OTHER'];p=(v.get(c,0)+F(1,10))/(sum(v.values())+(len(ALPHABET)+1)*F(1,10));v=m['c1'].get(('OTHER',context[-1]),{});p=(v.get(c,0)+20*p)/(sum(v.values())+20);v=m['c2'].get(('OTHER',context),{});return (v.get(c,0)+20*p)/(sum(v.values())+20)
def source_probability(m,previous,target,ending=False,prefix=False):
 if prefix and not target:return F(1)
 padded='^^'+target+('' if prefix else '$');prob=F(1)
 for i in range(2,len(padded)):
  c=padded[i];p=source_next(m,padded[i-2:i],c)
  if ending and i==2 and previous:v=m['first'].get(previous[-1],{});p=(v.get(c,0)+20*p)/(sum(v.values())+20)
  prob*=p
 return prob
cases=rows=identities=0
for ci,case in enumerate(CASES):
 m=fitted(case['pairs']);raw_bound=F(1,10)/(m['N']+(len(ALPHABET)+1)*F(1,10))*(F(20,m['N']+20))**2;edit_bound=min(ap(m,pos,'STOP') for pos in ('INTERIOR','END'));ending_bound=F(20,len(case['pairs'])+20)*raw_bound
 snapshot=dict(name=case['name'],pairs=case['pairs'],alignments=m['alignments'],action_counts={k:dict(sorted(v.items())) for k,v in sorted(m['ac'].items())},emission_counts={k:dict(sorted(v.items())) for k,v in sorted(m['ec'].items())},ending_first_counts={k:dict(sorted(v.items())) for k,v in sorted(m['first'].items())},source_counts2=[dict(role=r,context=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(m['c2'].items())],source_counts1=[dict(role=r,previous=c,counts=dict(sorted(v.items()))) for (r,c),v in sorted(m['c1'].items())],source_counts0=[dict(role=r,counts=dict(sorted(v.items()))) for r,v in sorted(m['c0'].items())],source_character_EOS_events=m['N'],edit_stop_bound=edit_bound,raw_stop_bound=raw_bound,ending_stop_bound=ending_bound);assert load(R/f'fit_{ci}.json')==encode(snapshot)
 records=[];emission=[];mass=[]
 for previous in PREVIOUS:
  er=[]
  for start in range(len(previous)+1):
   r=emission_row(m,previous,start);assert r['stop']+sum(r['emissions'].values(),F())==1 and r['stop']>=edit_bound;er.append(r);emission.append(dict(previous=previous,start_input=start,stop=r['stop'],emissions=[dict(next_input=i,character=c,probability=p) for (i,c),p in sorted(r['emissions'].items())]));rows+=1
  local=[]
  for target in WORDS:
   edit_p,_=word(m,previous,target);edit_prefix,states=word(m,previous,target,True);assert edit_p==sum((p*er[i]['stop'] for i,p in states.items()),F());raw_p=source_probability(m,previous,target);ending_p=source_probability(m,previous,target,True);raw_prefix=source_probability(m,previous,target,prefix=True);ending_prefix=source_probability(m,previous,target,True,True);record=dict(previous=previous,target=target,word=dict(RAW=raw_p,ENDING=ending_p,EDIT=edit_p,MIX=(1-MIX_WEIGHT)*ending_p+MIX_WEIGHT*edit_p),prefix=dict(RAW=raw_prefix,ENDING=ending_prefix,EDIT=edit_prefix,MIX=(1-MIX_WEIGHT)*ending_prefix+MIX_WEIGHT*edit_prefix));assert all(p>0 for p in record['word'].values());records.append(record);local.append(record);cases+=1
  assert source_probability(m,previous,'')>=raw_bound and source_probability(m,previous,'',True)>=ending_bound
  for name in ('RAW','ENDING','EDIT','MIX'):
   completed=sum((r['word'][name] for r in local if len(r['target'])<4),F());surviving=sum((r['prefix'][name] for r in local if len(r['target'])==4),F());assert completed+surviving==1;mass.append(dict(previous=previous,density=name,complete_through3=completed,surviving4=surviving,total=completed+surviving));identities+=1
 assert readgz(R/f'probabilities_{ci}.jsonl.gz')==encode(records) and readgz(R/f'emission_rows_{ci}.jsonl.gz')==encode(emission) and readgz(R/f'mass_identities_{ci}.jsonl.gz')==encode(mass)
 dump(R/'audit_progress.json',dict(fits=ci+1,cases=cases,effective_rows=rows,mass_identities=identities,labelled_complete_paths=complete_paths,seconds=time.perf_counter()-T));assert time.perf_counter()-T<=900
assert (cases,rows,identities)==(1395,147,180);s=load(R/'producer_summary.json');assert s['scientific_fixtures']==32 and s['word_probabilities']==s['prefix_probabilities']==5580 and s['operational'];numerical=time.perf_counter()-T;pred=dict(all13_alignments_1395_cases_5580_word_probabilities_exact=True,all5580_prefixes_147_rows_180_mass_identities_exact=True,all32_fixtures_typed_limits_underflow_retention_pass=True,operational_producer300_independent900_peak1GiB=s['operational'] and numerical<=900);prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_qualification_pass=all(pred.values()),fits=3,fit_pairs=13,fit_alignment_paths_enumerated=alignment_paths,cases=1395,word_probabilities=5580,prefix_probabilities=5580,labelled_complete_edit_paths=complete_paths,effective_rows=147,mass_identities=180,scientific_fixtures=32,independent_explicit_alignment_edit_paths_source_counts_no_probability_import=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',cases=1395,edit_paths=complete_paths))

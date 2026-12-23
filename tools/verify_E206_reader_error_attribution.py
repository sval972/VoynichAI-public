from pathlib import Path
import sys,gzip,json,itertools,time,subprocess
from fractions import Fraction
from collections import Counter,defaultdict
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E206/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E206_preregistration.json');start=time.perf_counter()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 23 tests' in q.stderr;allpaths_examined=0

def moves(a,b,i,j):
 if i<len(a):yield i+1,j,1,'delete'
 if j<len(b):yield i,j+1,1,'insert'
 if i<len(a) and j<len(b):yield i+1,j+1,int(a[i]!=b[j]),'match' if a[i]==b[j] else 'substitute'
def exhaustive(a,b):
 paths=[]
 def walk(i,j,cost,path):
  if i==len(a) and j==len(b):paths.append((cost,path));return
  for x,y,c,op in moves(a,b,i,j):walk(x,y,cost+c,path+[(i,j,x,y,op)])
 walk(0,0,0,[]);minimum=min(x[0] for x in paths);best=[p for c,p in paths if c==minimum];edge=Counter(e for p in best for e in p);return minimum,len(best),edge,len(paths)

def independent_graph(a,b):
 n=len(a);m=len(b);large=n+m+1;d=[[large]*(m+1) for _ in range(n+1)];d[0][0]=0
 for i in range(n+1):
  for j in range(m+1):
   for x,y,c,op in moves(a,b,i,j):d[x][y]=min(d[x][y],d[i][j]+c)
 suffix=[[large]*(m+1) for _ in range(n+1)];suffix[n][m]=0;graph={}
 for i in range(n,-1,-1):
  for j in range(m,-1,-1):
   if i<n or j<m:suffix[i][j]=min(c+suffix[x][y] for x,y,c,op in moves(a,b,i,j))
 for i in range(n+1):
  for j in range(m+1):graph[i,j]=[(x,y,op) for x,y,c,op in moves(a,b,i,j) if d[i][j]+c+suffix[x][y]==d[n][m]]
 f=defaultdict(int);f[0,0]=1
 for i in range(n+1):
  for j in range(m+1):
   for x,y,op in graph[i,j]:f[x,y]+=f[i,j]
 back=defaultdict(int);back[n,m]=1
 for i in range(n,-1,-1):
  for j in range(m,-1,-1):
   if i<n or j<m:back[i,j]=sum(back[x,y] for x,y,op in graph[i,j])
 assert f[n,m]==back[0,0] and d[n][m]==suffix[0][0];edge=Counter()
 for (i,j),out in graph.items():
  for x,y,op in out:
   number=f[i,j]*back[x,y]
   if number:edge[i,j,x,y,op]=number
 return d[n][m],f[n,m],edge

def inspect(saved,a,b,expected):
 cost,total,counts=expected;assert saved['reference']==a and saved['predicted']==b and saved['edit_distance']==cost and saved['optimal_alignment_paths']==total;actual={};ops={k:Fraction(0) for k in ('match','substitute','delete','insert')}
 for z in saved['events']:
  i,j,x,y,op=z['from_reference'],z['from_predicted'],z['to_reference'],z['to_predicted'],z['operation'];key=i,j,x,y,op;assert key not in actual;actual[key]=z['path_numerator'];assert z['path_denominator']==total;ri=i if x>i else None;pi=j if y>j else None;assert z['reference_index']==ri and z['predicted_index']==pi;assert z['reference_label']==(a[ri] if ri is not None else None) and z['predicted_label']==(b[pi] if pi is not None else None);ops[op]+=Fraction(z['path_numerator'],total)
 assert actual==dict(counts)
 for k,v in ops.items():assert saved['operation_expectations'][k]==dict(numerator=v.numerator,denominator=v.denominator)
 assert ops['delete']+ops['substitute']+ops['insert']==cost and ops['match']+ops['delete']+ops['substitute']==len(a) and ops['match']+ops['insert']+ops['substitute']==len(b)
seq=[list(x) for n in range(4) for x in itertools.product((2,3),repeat=n)];grid=load(O/'qualification_grid.json');assert len(grid)==225
for z,(a,b) in zip(grid,itertools.product(seq,repeat=2)):
 cost,total,counts,paths=exhaustive(a,b);allpaths_examined+=paths;inspect(z,a,b,(cost,total,counts));assert independent_graph(a,b)==(cost,total,counts)
if '--qualification-only' in sys.argv:
 assert not (O/'qualification_validation.json').exists();dump(O/'qualification_validation.json',dict(status='pass',verifier_sha256=sha(__file__),qualified_pairs=225,complete_small_alignment_paths_examined=allpaths_examined,source_endpoint_attributions_not_accessed=True));print(load(O/'qualification_validation.json'));raise SystemExit(0)
qualification=load(O/'qualification_validation.json');assert qualification['status']=='pass' and qualification['qualified_pairs']==225 and qualification['complete_small_alignment_paths_examined']==allpaths_examined and qualification['verifier_sha256']==sha(__file__)
source=[json.loads(t) for t in Path('results/E198/v1/endpoint_outputs.jsonl').read_text(encoding='utf8').splitlines()];records=[json.loads(t) for t in gzip.decompress((O/'attributions.jsonl.gz').read_bytes()).decode('utf8').splitlines()];assert len(source)==len(records)==2048;edgechecks=0
# Flat additive event counters avoid importing the production aggregation.
linecounts=Counter();supports=Counter();classsupport=Counter();possupport=Counter();eventcounts=defaultdict(Fraction);classcounts=defaultdict(Fraction);poscounts=defaultdict(Fraction);paircounts=defaultdict(Fraction)
for i,(z,rec) in enumerate(zip(source,records)):
 assert {k:rec[k] for k in ('index','arm','mode','role','subset')}=={k:z[k] for k in ('index','arm','mode','role','subset')};a=z['target_labels'];b=z['predicted_labels'];expected=independent_graph(a,b);inspect(rec['attribution'],a,b,expected);assert expected[0]==z['edit_errors'];edgechecks+=len(expected[2]);g=z['arm'],z['mode'],z['role'],z['subset'];linecounts[g]+=1;supports[g,'reference']+=len(a);supports[g,'predicted']+=len(b);supports[g,'errors']+=expected[0];supports[g,'ambiguous']+=expected[1]>1
 for cid in range(32):classsupport[g,cid,'reference']+=a.count(cid);classsupport[g,cid,'predicted']+=b.count(cid)
 for j,cid in enumerate(a):position='singleton' if len(a)==1 else 'first' if j==0 else 'last' if j==len(a)-1 else 'interior';possupport[g,position,cid]+=1
 for (ri,pi,x,y,op),number in expected[2].items():
  w=Fraction(number,expected[1]);eventcounts[g,op]+=w
  if x>ri:
   cid=a[ri];classcounts[g,cid,'substitute_out' if op=='substitute' else op]+=w;position='singleton' if len(a)==1 else 'first' if ri==0 else 'last' if ri==len(a)-1 else 'interior';poscounts[g,position,cid,op]+=w
  if y>pi and op in ('substitute','insert'):classcounts[g,b[pi],'substitute_in' if op=='substitute' else op]+=w
  if op=='substitute':paircounts[g,a[ri],b[pi]]+=w
 if (i+1)%256==0:print(dict(verified_rows=i+1,edgechecks=edgechecks,seconds=time.perf_counter()-start),flush=True)
def ratio(v):return dict(numerator=v.numerator,denominator=v.denominator)
def groupfields(g):return dict(arm=g[0],mode=g[1],role=g[2],subset=g[3])
groups=[];classes=[];positions=[];pairs=[]
for g,count in sorted(linecounts.items()):
 groups.append(dict(**groupfields(g),lines=count,reference_labels=supports[g,'reference'],predicted_labels=supports[g,'predicted'],edit_errors=supports[g,'errors'],ambiguous_alignments=supports[g,'ambiguous'],operation_expectations={op:ratio(eventcounts[g,op]) for op in ('match','substitute','delete','insert')}))
 for cid in range(32):classes.append(dict(**groupfields(g),class_id=cid,reference_support=classsupport[g,cid,'reference'],predicted_support=classsupport[g,cid,'predicted'],**{op:ratio(classcounts[g,cid,op]) for op in ('match','substitute_out','substitute_in','delete','insert')}))
for (g,p,cid),count in sorted(possupport.items()):positions.append(dict(**groupfields(g),position=p,class_id=cid,reference_support=count,**{op:ratio(poscounts[g,p,cid,op]) for op in ('match','substitute','delete')}))
for (g,a,b),v in sorted(paircounts.items()):pairs.append(dict(**groupfields(g),reference_class_id=a,predicted_class_id=b,expected_substitutions=ratio(v)))
expected=dict(groups=groups,classes=classes,positions=positions,substitution_pairs=pairs);assert load(O/'attribution_summary.json')==expected;s=load(O/'summary.json');assert s['qualified_small_pairs']==225 and s['endpoint_rows']==2048 and s['FIT_rows']==1408 and s['background_rows']==640 and s['ambiguous_endpoint_alignments']==sum(z['attribution']['optimal_alignment_paths']>1 for z in records);assert s['group_summary_rows']==len(groups) and s['class_summary_rows']==len(classes) and s['position_summary_rows']==len(positions) and s['substitution_pair_rows']==len(pairs);assert not s['CAL_FINAL_native_exposed'] and s['no_new_training_or_decoder_selection'] and s['exploratory_after_endpoint_metrics_seen'];# Reconstruct new exact comparisons from the independently aggregated group rows.
def pooled(arm,mode,roles):
 rows=[z for z in groups if z['arm']==arm and z['mode']==mode and z['role'] in roles]
 assert rows and all(any(z['role']==r for z in rows) for r in roles)
 return dict(arm=arm,mode=mode,roles=list(roles),lines=sum(z['lines'] for z in rows),reference_labels=sum(z['reference_labels'] for z in rows),predicted_labels=sum(z['predicted_labels'] for z in rows),edit_errors=sum(z['edit_errors'] for z in rows),ambiguous_alignments=sum(z['ambiguous_alignments'] for z in rows),operation_expectations={op:ratio(sum((Fraction(z['operation_expectations'][op]['numerator'],z['operation_expectations'][op]['denominator']) for z in rows),Fraction(0))) for op in ('match','substitute','delete','insert')})
source_names=('fit01','fit02','fit03','fit04');totals=[pooled(a,m,source_names) for a in ('paired_near','mispaired_near','paired_wide','mispaired_wide') for m in ('greedy','beam32')];contrasts=[]
def F(z):return Fraction(z['numerator'],z['denominator'])
for name in source_names:
 near=pooled('paired_near','beam32',(name,));wide=pooled('paired_wide','beam32',(name,));assert near['reference_labels']==wide['reference_labels'] and near['lines']==wide['lines'];contrasts.append(dict(source=name,near=near,wide=wide,wide_minus_near_operations={op:ratio(F(wide['operation_expectations'][op])-F(near['operation_expectations'][op])) for op in ('match','substitute','delete','insert')},wide_minus_near_predicted_labels=wide['predicted_labels']-near['predicted_labels'],deletion_reduction=F(wide['operation_expectations']['delete'])<F(near['operation_expectations']['delete']),emitted_label_increase=wide['predicted_labels']>near['predicted_labels']))
wide=next(x for x in totals if x['arm']=='paired_wide' and x['mode']=='beam32');ops=wide['operation_expectations'];comparison=dict(pooled_all8configurations=totals,paired_beam_source_comparisons=contrasts,predicates=dict(deletion_reduction_each_source=all(x['deletion_reduction'] for x in contrasts),emitted_labels_increase_each_source=all(x['emitted_label_increase'] for x in contrasts),wide_pooled_omission_still_dominant=F(ops['delete'])>max(F(ops['substitute']),F(ops['insert']))),uniform_means_not_physical_posterior=True,adaptive_after_endpoint_metrics=True);assert load(O/'context_comparisons.json')==comparison
old_records=[json.loads(t) for t in gzip.decompress(Path('results/E195/v1/attributions.jsonl.gz').read_bytes()).decode('utf8').splitlines()];oldnear=[{**z,'arm':z['arm'].replace('_pixel','_near',1)} for z in old_records if '_pixel' in z['arm']];newnear=[z for z in records if '_near' in z['arm']];assert len(oldnear)==len(newnear)==1024 and oldnear==newnear
old_summary=load('results/E195/v1/attribution_summary.json')
for key,values in expected.items():
 old=[{**z,'arm':z['arm'].replace('_pixel','_near',1)} for z in old_summary[key] if '_pixel' in z['arm']];new=[z for z in values if '_near' in z['arm']];assert old==new

prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=23,exhaustively_qualified_pairs=225,complete_small_alignment_paths_examined=allpaths_examined,endpoint_successor_graphs_verified=2048,exact_edge_attributions_verified=edgechecks,group_rows_verified=len(groups),class_rows_verified=len(classes),position_rows_verified=len(positions),substitution_rows_verified=len(pairs),all_rational_coverage_and_error_identities_exact=True,exact_E195_near_attribution_records=1024,all_near_summary_families_bit_exact=True,context_predicates_verified=3,CAL_FINAL_native_exposed=False,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-start));print(load(O/'validation.json'))

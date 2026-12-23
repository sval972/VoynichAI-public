"""Independent E023 occurrence laws, rational means and category-support replay."""
import sys,json,gzip,math,subprocess,time
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as Q
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_exact_similarity import check_priors
from tools.run_development_models import load,sha,dump
from tools.verify_conditional_similarity import layout,distance,compare
B=R/'results/E023/v1';END=('equal','one','near')
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]
def packed(q):return {'numerator':q.numerator,'denominator':q.denominator,'value':float(q)}

def law(left,right,same):
 n=sum(left.values());m=sum(right.values());den=n*m-int(same)*n
 equal=sum(count*right.get(form,0) for form,count in left.items())-int(same)*n
 one=sum(c*d for a,c in left.items() for b,d in right.items() if a!=b and distance(a,b)==1)
 assert den>0 and equal>=0 and one>=0 and equal+one<=den
 return [equal,one,den-equal-one],den

def aggregates(rows):
 group_rows=defaultdict(list)
 for row in rows:group_rows[row['group']].append(row)
 by={}
 for g,items in sorted(group_rows.items()):
  by[g]={'pairs':len(items),'endpoints':{}}
  for e in END:
   obs=0;expected=Q();mutable=fixed0=fixed1=mutablepositive=0
   for row in items:
    a,b,c=row['numerators'];den=row['denominator'];num=a if e=='equal' else b if e=='one' else a+b;p=Q(num,den);flag=row['observed_category']==0 if e=='equal' else row['observed_category']==1 if e=='one' else row['observed_category']<2
    assert row['numerators'][row['observed_category']]>0
    obs+=flag;expected+=p;mutable+=0<num<den;fixed0+=num==0;fixed1+=num==den;mutablepositive+=flag and 0<num<den
   count=len(items);assert mutable+fixed0+fixed1==count;assert obs==fixed1+mutablepositive
   by[g]['endpoints'][e]={'observed_count':obs,'expected_count':packed(expected),'observed_rate':packed(Q(obs,count)),'expected_rate':packed(expected/count),'residual':packed((obs-expected)/count),'mutable_pairs':mutable,'constant_zero':fixed0,'constant_one':fixed1,'mutable_observed_positives':mutablepositive,'lower_envelope':packed(Q(fixed1,count)),'upper_envelope':packed(Q(fixed1+mutable,count))}
 result={'groups':by,'aggregate':{},'support':{e:{key:sum(g['endpoints'][e][key] for g in by.values()) for key in ['mutable_pairs','constant_zero','constant_one','observed_count','mutable_observed_positives']} for e in END}}
 for weighting in ['equal_group','pair_weighted']:
  result['aggregate'][weighting]={}
  weights={g:Q(1,len(by)) if weighting=='equal_group' else Q(v['pairs'],len(rows)) for g,v in by.items()}
  for e in END:
   sums={key:Q() for key in ['observed','expected','residual','mutable_fraction','lower_envelope','upper_envelope']}
   for g,v in by.items():
    x=v['endpoints'][e];w=weights[g]
    for dest,source in [('observed','observed_rate'),('expected','expected_rate'),('residual','residual'),('lower_envelope','lower_envelope'),('upper_envelope','upper_envelope')]:z=x[source];sums[dest]+=w*Q(z['numerator'],z['denominator'])
    sums['mutable_fraction']+=w*Q(x['mutable_pairs'],v['pairs'])
   assert sums['observed']-sums['expected']==sums['residual'];assert sums['upper_envelope']-sums['lower_envelope']==sums['mutable_fraction'];result['aggregate'][weighting][e]={k:packed(v) for k,v in sums.items()}
  def value(e,k):v=result['aggregate'][weighting][e][k];return Q(v['numerator'],v['denominator'])
  for key in ['observed','expected','residual']:assert value('near',key)==value('equal',key)+value('one',key)
 return result

def main():
 start=time.perf_counter();check_priors();r=load(B/'results.json');assert r['provenance']==load(B/'provenance.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(B/p)==h,p
 old=load('results/E022/v2/results.json');total=0;lawcount=0
 for name,c in old['configurations'].items():
  view,unit=name.rsplit('|',1);base=R/'results/E022/v2'/view.replace('|','_')/unit;records=gz(base/'prepared.jsonl.gz')
  for scope,previous in c['scopes'].items():
   words,pos,pairs,cells,recipients,support=layout(records,scope);assert cells==gz(base/scope/'cells.jsonl.gz');owners={i:k for k,c in enumerate(cells) for i in c['indices']};freq=[Counter(words[i] for i in c['indices']) for c in cells];cache={};expected=[]
   for a,b,g in pairs:
    x,y=owners[a],owners[b]
    if (x,y) not in cache:cache[x,y]=law(freq[x],freq[y],x==y)
    nums,den=cache[x,y];expected.append({'a':a,'b':b,'group':g,'left_cell':x,'right_cell':y,'observed_category':min(2,distance(words[a],words[b])),'numerators':nums,'denominator':den})
   folder=R/r['configurations'][name][scope]['path'];assert expected==gz(folder/'pair_laws.jsonl.gz');actual=aggregates(expected);actual['pairs']=len(pairs);actual['distinct_cell_pair_laws']=len(cache);actual['monte_carlo_comparison']={}
   obs=load(base/scope/'observed.json')
   for g,v in actual['groups'].items():
    assert v['pairs']==obs['groups'][g]['pairs']
    for e in END:assert v['endpoints'][e]['observed_count']==obs['groups'][g][e]
   for weight in ['equal_group','pair_weighted']:
    actual['monte_carlo_comparison'][weight]={}
    for e in END:
     stats=actual['aggregate'][weight][e];saved=previous['summary'][weight][e];compare(stats['observed']['value'],saved['observed']);m=stats['expected']['value'];diff=saved['reference_mean']-m;se=saved['reference_mean_mc_se'];actual['monte_carlo_comparison'][weight][e]={'saved_mean':saved['reference_mean'],'exact_mean':m,'saved_minus_exact':diff,'saved_mc_se':se,'difference_over_mc_se':diff/se if se else None}
   for e in END:assert actual['support'][e]['mutable_pairs']<=support['affected_pairs']
   compare(actual,load(folder/'summary.json'));compare(actual,r['configurations'][name][scope]['summary']);total+=len(pairs);lawcount+=len(cache)
  print('Verified',name,round(time.perf_counter()-start,2),flush=True)
 assert total==r['pair_laws']
 for unit in ['EVA','STA']:
  for policy in ['uncertain-join-v1','uncertain-split-v1']:
   for scope in ['FOLIO','LOCUS']:assert r['configurations']['IT|strict-v1|'+unit][scope]['summary']==r['configurations']['IT|'+policy+'|'+unit][scope]['summary']
 tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=R,capture_output=True,text=True);log=tests.stdout+tests.stderr;assert tests.returncode==0,log;assert 'Ran 198 tests' in log
 v={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha('tools/verify_exact_similarity.py'),'pair_laws':total,'distinct_cell_pair_laws_summed':lawcount,'configurations_scopes':24,'checks':['All prior and failed-v1 preservation hashes','Every pair law from independent frequency counts and full DP distances','Exact rational group/aggregate expectations and support identities','Observed counts and original weights identical to E022','Same-cell occurrence exclusion, attainable observations, metric support upper bound','All IT duplicate policies exact'],'elapsed_seconds':time.perf_counter()-start}
 if (B/'validation.json').exists():print('Repeat replay passed; original validation preserved',v);return
 (B/'unit_tests.txt').write_text(log,encoding='utf-8');v['test_output_sha256']=sha(B/'unit_tests.txt');dump(B/'validation.json',v);print(v)
if __name__=='__main__':main()

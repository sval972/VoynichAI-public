"""Independent E017 source-group/count and integer-rational probability replay."""
import csv,gzip,hashlib,json,math,random,subprocess,sys,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_matched_prediction import check_priors
from tools.run_development_models import load,sha,dump,get_views
from tools.verify_unit_audit import independent_encode
from tools.verify_window_benchmark import gz,digest,rng,summary,close
B=R/'results/E017/v1';MODELS=['U','CTX','EDGE'];GAINS=['U_minus_CTX','U_minus_EDGE','CTX_minus_EDGE']

def ex(windows):
 return [{'window_index':i,'position':j,'x':w[j][-1],'y':w[j+1][0],'c':[min(3,len(w[j])),min(3,len(w[j+1])),j]} for i,w in enumerate(windows) for j in range(3)]

def inspect_fit(training,evaluation,modelrow,predrow,scorerow):
 train=ex(training);test=ex(evaluation);assert predrow['examples']==test;vocab=sorted(set(e['y'] for e in train));ids={y:i+1 for i,y in enumerate(vocab)};A=len(vocab)+1;N=len(train);yc=Counter(ids[e['y']] for e in train);cy=defaultdict(Counter);xy=defaultdict(Counter);endings=set()
 for e in train:c=tuple(e['c']);cy[c][ids[e['y']]]+=1;xy[(e['x'],c)][ids[e['y']]]+=1;endings.add(e['x'])
 snapshot={'vocabulary':vocab,'alphabet_with_unknown':A,'fitting_examples':N,'outcome_counts':[yc[i] for i in range(A)],
 'controls':[{'c':list(c),'n':sum(v.values()),'outcomes':[[i,n] for i,n in sorted(v.items())]} for c,v in sorted(cy.items())],
 'edges':[{'x':x,'c':list(c),'n':sum(v.values()),'outcomes':[[i,n] for i,n in sorted(v.items())]} for (x,c),v in sorted(xy.items())],
 'nominal_parameters':{'U':A-1,'CTX_extra':len(cy)*(A-1),'EDGE_extra':len(xy)*(A-1)}}
 assert modelrow['model']==snapshot and scorerow['alphabet_with_unknown']==A and scorerow['nominal_parameters']==snapshot['nominal_parameters'];predictions=predrow['predictions'];assert len(predictions)==len(test);bits={m:[] for m in MODELS};knownbits={m:[] for m in MODELS};coverage=Counter();known=0
 # Normalization follows exact count totals at every backoff: sums of integer numerators equal the corresponding denominators.
 u_den=2*N+A;assert sum(2*yc[i]+1 for i in range(A))==u_den
 for c,v in cy.items():assert sum(v.values())==sum(n for i,n in v.items())
 for e,p in zip(test,predictions):
  target=ids.get(e['y'],0);c=tuple(e['c']);x=e['x'];nc=sum(cy.get(c,{}).values());nx=sum(xy.get((x,c),{}).values());u_num=2*yc[target]+1
  c_num=cy.get(c,{}).get(target,0)*u_den+20*u_num;c_den=(nc+20)*u_den;e_num=xy.get((x,c),{}).get(target,0)*c_den+20*c_num;e_den=(nx+20)*c_den
  probs={'U':u_num/u_den,'CTX':c_num/c_den,'EDGE':e_num/e_den};is_known=target!=0;assert p['target_id']==target and p['known_target']==is_known;known+=is_known
  flags={'unseen_control':c not in cy,'unseen_edge_context':(x,c) not in xy,'unseen_ending':x not in endings}
  for k,v in flags.items():assert p[k]==v;coverage[k]+=v
  for m,q in probs.items():
   assert q>0 and q<=1;close(p['probabilities'][m],q);value=-math.log2(q);close(p['bits'][m],value);bits[m].append(value)
   if is_known:knownbits[m].append(value)
 score=scorerow['score'];n=len(test);assert score['boundaries']==n and score['known_boundaries']==known and score['unknown_boundaries']==n-known
 for k,v in coverage.items():assert score[k]==v
 totals={m:math.fsum(bits[m]) for m in MODELS};kt={m:math.fsum(knownbits[m]) for m in MODELS}
 for m in MODELS:
  close(score['bits'][m],totals[m]);close(score['bits_per_boundary'][m],totals[m]/n);close(score['known_bits'][m],kt[m])
  if known:close(score['known_bits_per_boundary'][m],kt[m]/known)
  else:assert score['known_bits_per_boundary'][m] is None
 for gain in GAINS:
  a,b=gain.split('_minus_');close(score['gain'][gain],(totals[a]-totals[b])/n)
  if known:close(score['known_gain'][gain],(kt[a]-kt[b])/known)
  else:assert score['known_gain'][gain] is None
 return n

def check_summary(rows,saved):
 assert set(saved)==({str(b) for b in [128,512]} if rows else set())
 for budget in saved:
  rs=[x for x in rows if x['budget']==int(budget)];s=saved[budget];total=sum(x['score']['boundaries'] for x in rs);known=sum(x['score']['known_boundaries'] for x in rs);kt={m:math.fsum(x['score']['known_bits'][m] for x in rs) for m in MODELS}
  assert (s['evaluation_boundaries'],s['known_boundaries'],s['unknown_targets'])==(total,known,total-known);close(s['unknown_rate'],(total-known)/total)
  for m in MODELS:
   if known:close(s['known_loss'][m],kt[m]/known)
   else:assert s['known_loss'][m] is None
   for k,v in summary([x['score']['bits_per_boundary'][m] for x in rs]).items():close(s['losses'][m][k],v)
  if known:close(s['known_primary_gain'],(kt['CTX']-kt['EDGE'])/known)
  else:assert s['known_primary_gain'] is None
  for g in GAINS:
   for k,v in summary([x['score']['gain'][g] for x in rs]).items():close(s['gains'][g][k],v)
  assert s['unseen_contexts']=={k:sum(x['score'][k] for x in rs) for k in ['unseen_control','unseen_edge_context','unseen_ending']}
  folds=sorted(set(x['fold'] for x in rs if 'fold' in x));assert set(s['fold_mean_gains'])==set(map(str,folds))
  for fold in folds:
   for g in GAINS:close(s['fold_mean_gains'][str(fold)][g],math.fsum(x['score']['gain'][g] for x in rs if x['fold']==fold)/sum(x['fold']==fold for x in rs))


def main():
 check_priors();result=load(B/'results.json');assert result['status']=='complete' and result['provenance']==load(B/'provenance.json')
 for p,h in result['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in result['artifacts'].items():assert sha(B/p)==h,p
 native=get_views();assert all(x['split']=='train' for rs in native.values() for x in rs);sources={name:[(x['locus_id'],x['folio_group'],x['tokens']) for x in rs] for name,rs in native.items()};historical={x['record_id']:x for x in gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz') if x['status']=='accepted'};sources['CW']=[(x['run_id'],x['page_event_path'],x['record_ids']) for x in gz(R/'results/E013/v1/runs.jsonl.gz')]
 pools={};selections={};fixedfolds=load('data/metadata/E005_development_folds.json')['folds'];old=load('results/E015/v1/results.json');rules=load('results/E008/v1/mapping_inventory.json');unitcache={};prediction_count=0;fitcount=0
 for name,segments in sources.items():
  pool=[{'segment_id':seg,'group_id':group,'start':i,'content':words[i:i+4]} for seg,group,words in segments for i in range(0,len(words)-3,4)];pools[name]=pool;fp=digest(pool);assert fp==result['families'][name]['fingerprint']==old['families'][name]['fingerprint'];gs=set(w['group_id'] for w in pool)
  if name=='CW':ordered=sorted(gs,key=lambda g:hashlib.sha256(('E017-historical-fold-v1|'+g).encode()).digest());folds={g:i%5 for i,g in enumerate(ordered)}
  else:folds={g:fixedfolds[g] for g in gs}
  folder=B/name.replace('|','_');assert load(folder/'folds.json')==folds;support=[];parts={}
  for fold in range(5):
   fit=[i for i,w in enumerate(pool) if folds[w['group_id']]!=fold];test=[i for i,w in enumerate(pool) if folds[w['group_id']]==fold];fg=set(pool[i]['group_id'] for i in fit);tg=set(pool[i]['group_id'] for i in test);assert not fg&tg
   support.append({'fold':fold,'fitting_windows':len(fit),'evaluation_windows':len(test),'fitting_groups':len(fg),'evaluation_groups':len(tg),'pass':len(fit)>=512 and len(test)>=64 and len(fg)>=4 and len(tg)>=2});parts[fold]=(fit,test)
  expected={'pass':all(x['pass'] for x in support),'folds':support};assert load(folder/'support.json')==expected==result['families'][name]['support'];draws=gz(folder/'draws.jsonl.gz');assert len(draws)==(80 if expected['pass'] else 0)
  for draw in draws:
   fold=draw['fold'];rep=draw['repetition'];fit,test=parts[fold];picked=rng('E017-fit-v1',fp,fold,rep).sample(fit,512);ev=sorted(rng('E017-eval-v1',fp,fold,rep).sample(test,64));assert draw['fitting_128']==sorted(picked[:128]) and draw['fitting_512']==sorted(picked) and draw['evaluation']==ev;assert set(draw['fitting_128'])<=set(draw['fitting_512']) and not set(picked)&set(ev)
  assert {(d['fold'],d['repetition']) for d in draws}==({(f,j) for f in range(5) for j in range(16)} if draws else set());selections[name]=draws
 # Source identity audit is additional metadata, never a revised grouping.
 pageevents=defaultdict(set)
 for x in historical.values():pageevents[x['physical_label']['page']].add(x['page_event_path'])
 duplicates=[key for key,v in pageevents.items() if len(v)>1];audit=load('results/E017/source_group_identity_audit.json');assert duplicates==[] and audit['duplicate_printed_labels']==[]
 allstats=load(B/'statistics.json')
 for config,info in result['configurations'].items():
  rr=load(info['path']);assert sha(info['path'])==info['sha256'] and rr['summary']==info['summary'];name=rr['family'];level=rr['level'];unit=rr['unit'];folder=(R/info['path']).parent
  for p,h in rr['artifacts'].items():assert sha(folder/p)==h,p
  models=gz(folder/'models.jsonl.gz');pred=gz(folder/'predictions.jsonl.gz');scores=gz(folder/'scores.jsonl.gz');assert scores==allstats[config] and len(models)==len(pred)==len(scores)==2*len(selections[name])==rr['fits'];assert rr['status']==('complete' if scores else 'failed_support')
  def convert(form):
   key=name.split('|')[0],unit,form
   if key not in unitcache:
    if unit in ['C','EVA']:value=list(form)
    elif unit=='M':
     at=[0]+[i for i in range(1,len(form)) if not unicodedata.category(form[i]).startswith('M')]+[len(form)];value=[form[a:b] for a,b in zip(at,at[1:])];assert ''.join(value)==form
    else:
     rs=rules[name.split('|')[0]]['scoped_rules'];value=[s['code'] for s in independent_encode(form,rs)];inv={x['code']:x['spelling'] for x in rs};assert ''.join(inv[x] for x in value)==form
    unitcache[key]=value
   return unitcache[key]
  def unitwindows(indices):
   content=[pools[name][i]['content'] for i in indices];forms=content if name!='CW' else [[historical[j][level] for j in w] for w in content];return [[convert(t) for t in w] for w in forms]
  index=0
  for draw in selections[name]:
   evaluation=unitwindows(draw['evaluation'])
   for budget in [128,512]:
    mr,pr,sr=models[index],pred[index],scores[index];index+=1
    for key,val in [('budget',budget),('fold',draw['fold']),('repetition',draw['repetition'])]:assert mr[key]==pr[key]==sr[key]==val
    prediction_count+=inspect_fit(unitwindows(draw['fitting_'+str(budget)]),evaluation,mr,pr,sr);fitcount+=1
  check_summary(scores,rr['summary']);print('Verified '+config,flush=True)
 # Independent synthetic generator uses explicit symbol-index draws.
 sd=B/'synthetic';streams=gz(sd/'streams.jsonl.gz');models=gz(sd/'models.jsonl.gz');pred=gz(sd/'predictions.jsonl.gz');scores=gz(sd/'scores.jsonl.gz');assert len(streams)==128 and len(models)==len(pred)==len(scores)==256;synthetic_predictions=0;truths={}
 for index,stream in enumerate(streams):
  k=stream['alphabet_size'];eta=stream['eta'];rep=stream['repetition'];generator=rng('E017-synthetic-v1',k,eta,rep);alphabet=list('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')[:k];windows=[]
  for wi in range(576):
   window=[]
   for j in range(4):
    if j==0:first=alphabet[generator._randbelow(k)]
    elif generator.random()<eta:first=window[-1][-1]
    else:first=alphabet[generator._randbelow(k)]
    window.append([first]+[alphabet[generator._randbelow(k)] for z in range(3)])
   windows.append(window)
  assert stream['training']==windows[:512] and stream['evaluation']==windows[512:]
  truth=math.fsum((((eta if a==b else 0)+(1-eta)/k)/k)*math.log2(((eta if a==b else 0)+(1-eta)/k)*k) for a in range(k) for b in range(k));close(stream['population_mi'],truth);truths[str(k)+'|'+str(eta)]=truth
  for j,budget in enumerate([128,512]):
   mr,pr,sr=models[2*index+j],pred[2*index+j],scores[2*index+j]
   for key,val in [('alphabet_size',k),('eta',eta),('repetition',rep),('budget',budget)]:assert mr[key]==pr[key]==sr[key]==val
   synthetic_predictions+=inspect_fit(windows[:budget],windows[512:],mr,pr,sr)
 ss=load(sd/'summary.json');assert ss==result['synthetic_summary'] and set(ss)==set(truths)
 for key,v in ss.items():
  close(v['population_mi'],truths[key]);k,eta=key.split('|');check_summary([x for x in scores if x['alphabet_size']==int(k) and x['eta']==float(eta)],v['summary'])
 assert {(x['alphabet_size'],x['eta'],x['repetition']) for x in streams}=={(k,e,j) for k in [8,32] for e in [0.,.25] for j in range(32)}
 print('Verified all synthetic streams and probabilities',flush=True)
 indices={c:{(x['budget'],x['fold'],x['repetition']):x for x in xs} for c,xs in allstats.items()};nativeconfigs=[c for c in allstats if not c.startswith('CW|')];historyconfigs=[c for c in allstats if c.startswith('CW|')];comparisons=[(a,b,'native_minus_historical') for a in nativeconfigs for b in historyconfigs];paired=[]
 for name in sources:
  if name=='CW':
   paired += [('CW|dipl|'+u,'CW|facs|'+u,'expanded_minus_abbreviated') for u in ['C','M']]
   paired += [('CW|'+l+'|M','CW|'+l+'|C','M_minus_C') for l in ['facs','dipl']]
  else:paired.append((name+'|native|STA',name+'|native|EVA','STA_minus_EVA'))
 def contrasts(filename,pairs):
  with (B/filename).open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
  expected={(a,b,kind,*key) for a,b,kind in pairs for key in set(indices[a])&set(indices[b])};actual={(x['a'],x['b'],x['kind'],int(x['budget']),int(x['fold']),int(x['repetition'])) for x in rows};assert actual==expected and len(rows)==len(expected)
  for x in rows:
   key=int(x['budget']),int(x['fold']),int(x['repetition']);close(float(x['primary_gain_difference']),indices[x['a']][key]['score']['gain']['CTX_minus_EDGE']-indices[x['b']][key]['score']['gain']['CTX_minus_EDGE'])
  return rows
 cross=contrasts('cross_source_contrasts.csv',comparisons);pairrows=contrasts('paired_contrasts.csv',paired)
 with (B/'learning_contrasts.csv').open(encoding='utf-8',newline='') as f:learning=list(csv.DictReader(f))
 assert {(x['config'],int(x['fold']),int(x['repetition'])) for x in learning}=={(c,f,j) for c in indices for b,f,j in indices[c] if b==512} and len(learning)==sum(len(x)//2 for x in indices.values())
 for x in learning:
  c=x['config'];f=int(x['fold']);j=int(x['repetition']);close(float(x['large_minus_small_primary_gain']),indices[c][(512,f,j)]['score']['gain']['CTX_minus_EDGE']-indices[c][(128,f,j)]['score']['gain']['CTX_minus_EDGE'])
 cs=load(B/'cross_source_summary.json');groups=defaultdict(list)
 for x in cross:groups[x['a']+' minus '+x['b']+' @'+x['budget']].append(float(x['primary_gain_difference']))
 assert set(cs)==set(groups)
 for key,values in groups.items():
  for k,v in summary(values).items():close(cs[key][k],v)
 it=[name for name in sources if name.startswith('IT|')]
 for unit in ['EVA','STA']:
  for name in it[1:]:assert allstats[name+'|native|'+unit]==allstats[it[0]+'|native|'+unit]
 assert result['real_fits']==fitcount and result['synthetic_fits']==len(scores) and result['cross_source_rows']==len(cross) and result['paired_rows']==len(pairrows) and result['learning_rows']==len(learning)
 tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-q'],cwd=R,capture_output=True,text=True);assert tests.returncode==0,tests.stdout+tests.stderr;log=B/'unit_tests.txt'
 if not log.exists():log.write_text(tests.stdout+tests.stderr,encoding='utf-8')
 validation={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(__file__),'test_output_sha256':sha(log),
 'real_fits_verified':fitcount,'real_boundary_predictions_verified':prediction_count,'synthetic_fits_verified':len(scores),'synthetic_boundary_predictions_verified':synthetic_predictions,'cross_source_rows_verified':len(cross),'paired_rows_verified':len(pairrows),'learning_rows_verified':len(learning),
 'checks':['All previous source/data/code/report hashes preserved','Independent group folds, gates, nested fitting draws and evaluation separation agree','All vocabulary/count snapshots and scalar probabilities match independent integer-rational formulae','Every score, known-outcome denominator, capacity/coverage and contrast independently reconstructs','All 128 synthetic streams, exact population-MI labels and calibration fits replay','Accepted historical records have no repeated printed page labels across event groups; IT policies identical','148 scientific tests pass; no main-holdout use']}
 target=B/'validation.json'
 if target.exists():assert load(target)['result_sha256']==validation['result_sha256'] and load(target)['verification_script_sha256']==validation['verification_script_sha256'];print('Repeat audit passes; original validation retained')
 else:dump(target,validation)
 print(json.dumps(validation,indent=2))
if __name__=='__main__':main()

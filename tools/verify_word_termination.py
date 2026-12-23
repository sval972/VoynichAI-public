"""Independent E046 count/probability/aggregate reconstruction; no model imports."""
import sys,math,json,hashlib,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
ALPHABET='abcdefghijklmnopqrstuvxyz';SYMBOLS=ALPHABET+'$';REL={'RM':('r','m'),'LM':('l','m'),'IIN_M':('iin','m')};PANELS=['ALL_EVA','STA_BOUNDARY'];MODELS=['Q']+[r+'_'+k for r in REL for k in ['GLOBAL','LINE']];checks=0
def close(a,b):
 global checks
 checks+=1;assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-10),(a,b)
def compare(a,b):
 if isinstance(a,dict):
  assert isinstance(b,dict) and set(a)==set(b),(set(a),set(b))
  for k in a:compare(a[k],b[k])
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b)
  for x,y in zip(a,b):compare(x,y)
 elif isinstance(a,float):close(a,b)
 else:assert a==b,(a,b)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
out=ROOT/'results/E046/v1';result=load(out/'results.json');assert result['status']=='complete';reg=load('data/metadata/E046_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<result['provenance']['created_utc']<result['created_utc'];assert not result['provenance']['main_holdout_used'];prior=prior_checks()
for p,h in result['provenance']['hashes'].items():assert sha(p)==h,p
members=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');assert Counter(v['split'] for v in split.values())==dict(train=47,validation=28,test=26);folds=load('data/metadata/E005_development_folds.json')['folds'];records={s:[] for s in ['ZL','IT']}
for row in readgz('results/E030/v1/records.jsonl.gz'):
 source=row['view'].split('|')[0]
 if row['view']!=source+'|strict-v1' or row['locus_id'] not in set(members[source+'|strict-v1|witness_matched']):continue
 assert row['split']==split[row['folio_group']]['split']=='train' and row['page'] in split[row['folio_group']]['pages'];assert row['locus_type'] in ['P0','P1'] and len(row['tokens'])>=3;records[source].append(row)
assert result['source_loci']=={s:len(v) for s,v in records.items()};maps=load('results/E008/v1/mapping_inventory.json');info_cache={}
def info(source,word,role,relation,panel):
 key=source,word,role,relation,panel
 if key in info_cache:return info_cache[key]
 ends=REL[relation];side=next((i for i,t in enumerate(ends) if word[-len(t):]==t),None)
 if side is None:want=dict(affected=False,reason='not_endpoint')
 else:
  base=word[:len(word)-len(ends[side])];words=[base+t for t in ends];prefixes=[];bounds=[]
  for w in words:
   spans=independent_encode(w,maps[source]['scoped_rules']);inv={r['code']:r['spelling'] for r in maps[source]['scoped_rules']};assert ''.join(inv[s['code']] for s in spans)==w;bounds.append(len(base) in {0,*[s['end'] for s in spans]});prefixes.append([s['code'] for s in spans if s['end']<=len(base)])
  compat=all(bounds) and prefixes[0]==prefixes[1];reason='empty_base' if base=='' else 'first_position' if role=='first' else 'canonical_boundary' if panel=='STA_BOUNDARY' and not compat else None;want=dict(affected=reason is None,reason=reason,side='AB'[side],base=base,words=words,boundary_compatible=compat)
 info_cache[key]=want;return want
frame=[];byconfig={}
for source in ['ZL','IT']:
 for c in ALPHABET:assert independent_encode(c,maps[source]['scoped_rules'])
 for panel in PANELS:
  rows=[]
  for r in records[source]:
   for i,w in enumerate(r['tokens']):
    role='first' if i==0 else 'last' if i+1==len(r['tokens']) else 'interior';rows.append(dict(id=r['view']+'|'+r['locus_id']+'|'+str(i),source=source,panel=panel,view=r['view'],locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],fold=folds[r['folio_group']],split='train',token_index=i,token=w,line_role=role,line_words=len(r['tokens']),source_sha256=r['source_sha256'],families={rel:info(source,w,role,rel,panel) for rel in REL}))
  byconfig[source+'|'+panel]=rows;frame+=rows
assert frame==readgz(out/'frame.jsonl.gz') and len(frame)==result['frame_rows'];all_scores={k:[] for k in byconfig};q_common={};baseline_files=choice_files=0
for source in ['ZL','IT']:
 for fold in range(5):
  fitting=[r for r in records[source] if folds[r['folio_group']]!=fold];evaluation=[r for r in records[source] if folds[r['folio_group']]==fold];fg=sorted({r['folio_group'] for r in fitting});eg=sorted({r['folio_group'] for r in evaluation});assert fitting and evaluation and not set(fg)&set(eg);words=[w for r in fitting for w in r['tokens']];vocabulary=set(words);u=Counter();one=defaultdict(Counter);two=defaultdict(Counter)
  for w in words:
   assert w and set(w)<=set(ALPHABET)
   context='^^'
   for c in w+'$':u[c]+=1;one[context[-1]][c]+=1;two[context][c]+=1;context=context[-1]+c
  dcache={};wcache={}
  def distribution(ctx):
   if ctx not in dcache:
    pu={c:(u[c]+.5)/(sum(u.values())+13) for c in SYMBOLS};m=one.get(ctx[-1],{});p1={c:(m.get(c,0)+20*pu[c])/(sum(m.values())+20) for c in SYMBOLS};m=two.get(ctx,{});p2={c:(m.get(c,0)+20*p1[c])/(sum(m.values())+20) for c in SYMBOLS}
    if ctx=='^^':
     divisor=1-p2['$'];p2={c:(0. if c=='$' else p2[c]/divisor) for c in SYMBOLS}
    close(sum(p2.values()),1.);dcache[ctx]=p2
   return dcache[ctx]
  def word_score(w):
   if w not in wcache:
    assert w and set(w)<=set(ALPHABET);context='^^';probs=[]
    for c in w+'$':probs.append(distribution(context)[c]);context=context[-1]+c
    wcache[w]=(-sum(math.log(p)/math.log(2) for p in probs),probs)
   return wcache[w]
  snap=load(out/('baseline_'+source+'_'+str(fold)+'.json'));baseline_files+=1;contexts=['^'+c for c in ALPHABET]+[a+b for a in ALPHABET for b in ALPHABET];minimum=min(distribution(ctx)['$'] for ctx in contexts);assert minimum>0;wanted=dict(alphabet=list(ALPHABET),eos='$',start='^',alpha=.5,strength=20,unigram=dict(u),m1=[dict(context=k,counts=dict(c)) for k,c in sorted(one.items())],m2=[dict(context=k,counts=dict(c)) for k,c in sorted(two.items())],fitting_tokens=len(words),vocabulary_types=len(vocabulary),vocabulary_sha256=hashlib.sha256(json.dumps(sorted(vocabulary),separators=(',',':')).encode()).hexdigest(),minimum_noninitial_eos_probability=minimum,context_rows_including_backoff=1+len(one)+len(two),nominal_parameter_upper_bound=(1+len(one)+len(two))*25);compare(snap,dict(source=source,fold=fold,fitting_groups=fg,evaluation_groups=eg,fitting_loci=[r['locus_id'] for r in fitting],evaluation_loci=[r['locus_id'] for r in evaluation],fitting_tokens_sha256=digest([r['tokens'] for r in fitting]),baseline=wanted))
  for panel in PANELS:
   fitrows=[r for r in byconfig[source+'|'+panel] if r['fold']!=fold];evalrows=[r for r in byconfig[source+'|'+panel] if r['fold']==fold];counts={};qs={};bases={}
   for rel in REL:
    eligible=[r for r in fitrows if r['families'][rel]['affected']];g={side:sum(r['families'][rel]['side']==side for r in eligible) for side in ['A','B']};roles={role:{side:sum(r['line_role']==role and r['families'][rel]['side']==side for r in eligible) for side in ['A','B']} for role in ['interior','last']};bs=sorted({r['families'][rel]['base'] for r in eligible});bases[rel]=set(bs);counts[rel]=dict(global_counts=g,role_counts=roles,fitting_bases=bs,probability_rows=dict(GLOBAL=1,LINE=3),choice_smoothing=dict(global_alpha=.5,role_strength=20));q=(g['B']+.5)/(g['A']+g['B']+1);qs[rel]={role:dict(GLOBAL=q,LINE=(c['B']+20*q)/(c['A']+c['B']+20)) for role,c in roles.items()}
   compare(load(out/('choices_'+source+'_'+panel+'_'+str(fold)+'.json')),dict(source=source,panel=panel,fold=fold,choices=counts));choice_files+=1;saved=readgz(out/('scores_'+source+'_'+panel+'_'+str(fold)+'.jsonl.gz'));assert len(saved)==len(evalrows)
   for row,actual in zip(evalrows,saved):
    bits,probs=word_score(row['token']);losses={k:bits for k in MODELS};pairs={}
    for rel,inf in row['families'].items():
     if not inf['affected']:continue
     qa,qb=[-word_score(w)[0] for w in inf['words']];mass=max(qa,qb)+math.log1p(math.exp(-abs(qa-qb)*math.log(2)))/math.log(2);q=qs[rel][row['line_role']];pi={k:p if inf['side']=='B' else 1-p for k,p in q.items()}
     for kind,p in pi.items():losses[rel+'_'+kind]=-mass-math.log2(p)
     pairs[rel]=dict(log2_Q_A=qa,log2_Q_B=qb,log2_pair_mass=mass,q_B=q,actual_choice=pi,seen_base=inf['base'] in bases[rel]);close(pi['GLOBAL']+(1-pi['GLOBAL']),1.)
    expected=dict(row,baseline_probabilities_including_eos=probs,losses=losses,pair_probabilities=pairs,seen_original_word=row['token'] in vocabulary);compare(expected,actual);key=source,fold,row['id']
    if key in q_common:compare(q_common[key],actual['baseline_probabilities_including_eos'])
    else:q_common[key]=actual['baseline_probabilities_including_eos']
    all_scores[source+'|'+panel].append(expected)
# Reconstruct all summaries independently from the independently computed per-token scores.
for config,rows in all_scores.items():
 groups=defaultdict(list)
 for row in rows:groups[row['folio_group']].append(row)
 folios=[]
 for group,rr in sorted(groups.items()):
  nc=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS};folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=nc,bits=bits,bpc={k:b/nc for k,b in bits.items()}))
 chars=sum(x['characters'] for x in folios);means={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) for k in MODELS};foldmeans={str(i):{k:math.fsum(f['bpc'][k] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for k in MODELS} for i in range(5)};contrasts={}
 for rel in REL:
  for a,b in [('Q',rel+'_GLOBAL'),('Q',rel+'_LINE'),(rel+'_GLOBAL',rel+'_LINE')]:
   subsets={}
   for kind in ['affected','unaffected','first','seen_base','unseen_base','seen_word','unseen_word']:
    rr=[]
    for row in rows:
     affected=row['families'][rel]['affected']
     keep={'affected':affected,'unaffected':not affected,'first':row['line_role']=='first','seen_word':row['seen_original_word'],'unseen_word':not row['seen_original_word']}.get(kind)
     if kind in ['seen_base','unseen_base']:keep=affected and row['pair_probabilities'][rel]['seen_base']==(kind=='seen_base')
     if keep:rr.append(row)
    subsets[kind]=dict(tokens=len(rr),saved_bits=math.fsum(r['losses'][a]-r['losses'][b] for r in rr))
   per=[dict(folio_group=f['folio_group'],saved_bits=f['bits'][a]-f['bits'][b]) for f in folios];den=math.fsum(abs(f['saved_bits']) for f in per);contrasts[a+'->'+b]=dict(mean_folio_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in foldmeans.values()),negative_folds=[int(i) for i,f in foldmeans.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in folios if f['bpc'][a]<f['bpc'][b]],per_folio_saved_bits=per,largest_absolute_folio_share=max(abs(f['saved_bits']) for f in per)/den if den else None,subsets=subsets)
 cross={a+'_LINE->'+b+'_LINE':means[a+'_LINE']-means[b+'_LINE'] for a,b in [('RM','LM'),('RM','IIN_M'),('LM','IIN_M')]};wanted=dict(tokens=len(rows),characters=chars,loci=len({r['locus_id'] for r in rows}),folios=folios,folio_count=len(folios),mean_folio_bpc=means,total_bits={k:math.fsum(f['bits'][k] for f in folios) for k in MODELS},weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/chars for k in MODELS},bits_per_token={k:math.fsum(f['bits'][k] for f in folios)/len(rows) for k in MODELS},fold_mean_folio_bpc=foldmeans,contrasts=contrasts,cross_family_LINE_mean_differences=cross);compare(wanted,result['configurations'][config])
for rel,d in result['decisions'].items():
 gates={}
 for source in ['ZL','IT']:
  x=result['configurations'][source+'|ALL_EVA']['contrasts'];gates[source]=dict(Q_to_LINE_positive=x['Q->'+rel+'_LINE']['mean_folio_gain']>0,GLOBAL_to_LINE_positive=x[rel+'_GLOBAL->'+rel+'_LINE']['mean_folio_gain']>0,GLOBAL_to_LINE_four_folds=x[rel+'_GLOBAL->'+rel+'_LINE']['positive_folds']>=4)
 assert d==dict(source_gates=gates,primary_success=all(all(g.values()) for g in gates.values()))
p=subprocess.run([sys.executable,'-m','unittest','tests.test_word_termination','tests.test_atomic_units'],cwd=ROOT,capture_output=True,text=True);assert p.returncode==0,p.stdout+p.stderr;(out/'scientific_tests.log').write_text(p.stdout+p.stderr,encoding='utf-8');v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),baseline_count_files=baseline_files,choice_count_files=choice_files,frame_rows=len(frame),independently_recomputed_scores=sum(map(len,all_scores.values())),numeric_checks=checks,scientific_tests=22,verifier_sha256=sha('tools/verify_word_termination.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)

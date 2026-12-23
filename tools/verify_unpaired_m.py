"""E047 independent snapshot/forward-bound/count/score/summary verification."""
import sys,math,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
MODELS=['Q','RM_GLOBAL','RM_LINE','LM_GLOBAL','LM_LINE','IIN_M_GLOBAL','IIN_M_LINE','M_GLOBAL','M_LINE'];PAIRS=[('Q','M_GLOBAL'),('Q','M_LINE'),('M_GLOBAL','M_LINE')]+[(r+'_'+k,'M_LINE') for r in ['RM','LM','IIN_M'] for k in ['GLOBAL','LINE']]+[(r+'_GLOBAL','M_GLOBAL') for r in ['RM','LM','IIN_M']];checks=0
def close(a,b):
 global checks
 checks+=1;assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-10),(a,b)
def compare(a,b):
 if isinstance(a,dict):
  assert isinstance(b,dict) and set(a)==set(b)
  for k in a:compare(a[k],b[k])
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b)
  for x,y in zip(a,b):compare(x,y)
 elif isinstance(a,float):close(a,b)
 else:assert a==b,(a,b)
out=ROOT/'results/E047/v1';r=load(out/'results.json');assert r['status']=='complete_pending_independent_forward_bounds';reg=load('data/metadata/E047_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<r['provenance']['created_utc']<r['created_utc'];assert not r['provenance']['main_holdout_used'];prior=prior_checks()
for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
frame=[x for x in readgz('results/E046/v1/frame.jsonl.gz') if x['panel']=='ALL_EVA'];split=load('data/metadata/folio_split.json');foldmap=load('data/metadata/E005_development_folds.json')['folds'];assert all(x['split']==split[x['folio_group']]['split']=='train' and x['fold']==foldmap[x['folio_group']] for x in frame);assert len({x['id'] for x in frame})==len(frame);all_scores={s:[] for s in ['ZL','IT']};bounds=[];vectors=0
for source in ['ZL','IT']:
 for fold in range(5):
  path=f'results/E046/v1/baseline_{source}_{fold}.json';snap=load(path)['baseline'];alphabet=snap['alphabet'];assert ''.join(alphabet)=='abcdefghijklmnopqrstuvxyz';symbols=alphabet+['$'];n=len(alphabet);states=[a+b for a in alphabet for b in alphabet];u=snap['unigram'];m1={x['context']:x['counts'] for x in snap['m1']};m2={x['context']:x['counts'] for x in snap['m2']};dcache={}
  def dist(ctx):
   if ctx not in dcache:
    p0=[(u.get(c,0)+.5)/(sum(u.values())+13) for c in symbols];c1=m1.get(ctx[-1],{});p1=[(c1.get(c,0)+20*p)/(sum(c1.values())+20) for c,p in zip(symbols,p0)];c2=m2.get(ctx,{});p2=[(c2.get(c,0)+20*p)/(sum(c2.values())+20) for c,p in zip(symbols,p1)]
    if ctx=='^^':p2=[p/(1-p2[-1]) for p in p2[:-1]]+[0.]
    assert min(p2)>=0;close(sum(p2),1.);dcache[ctx]=p2
   return dcache[ctx]
  saved=load(out/f'normalizer_{source}_{fold}.json');assert saved['source']==source and saved['fold']==fold and saved['baseline']==path and saved['baseline_sha256']==sha(path);assert saved['alphabet']==alphabet and saved['states']==states and saved['target']=='m';table=np.array([dist(s) for s in states],dtype=np.float64);initial=np.array(dist('^^'));one=np.array([dist('^'+a) for a in alphabet]);compare(table.tolist(),saved['transition_rows']);compare(initial.tolist(),saved['first_distribution']);compare(one.tolist(),saved['one_character_rows']);h=np.array(saved['h']);assert h.shape==(n*n,) and np.isfinite(h).all() and h.min()>=-1e-12 and h.max()<=1+1e-12;hit=np.array([s[-1]=='m' for s in states]);destination=np.array([(i%n)*n+c for i in range(n*n) for c in range(n)]);res=max(abs(h[i]-math.fsum(table[i,c]*h[(i%n)*n+c] for c in range(n))-table[i,-1]*hit[i]) for i in range(n*n));eps=float(table[:,-1].min());assert res<=1e-12 and res/eps<=1e-10;close(float(res),saved['residual_infinity']);close(eps,saved['minimum_internal_eos']);close(float(res/eps),saved['solution_error_bound']);close(float(np.max(abs(table.sum(axis=1)-1))),saved['row_sum_max_error'])
  mass=(initial[:-1,None]*one[:,:-1]).ravel();oneword=float(initial[:-1]@one[:,-1]);close(oneword,saved['one_character_word_mass']);close(float(mass.sum()),saved['two_character_prefix_mass']);z=saved['category_mass'];assert 0<z<1;close(float(mass@h),z);target=other=0.;steps=0
  while float(mass.sum())>1e-13 and steps<10000:
   stopped=mass*table[:,-1];target+=float(stopped[hit].sum());other+=float(stopped[~hit].sum());mass=np.bincount(destination,weights=(mass[:,None]*table[:,:-1]).ravel(),minlength=n*n);steps+=1
  survival=float(mass.sum());assert survival<=1e-13 and target-1e-12<=z<=target+survival+1e-12;assert abs(oneword+target+other+survival-1)<=1e-11;bounds.append(dict(source=source,fold=fold,iterations=steps,lower=target,upper=target+survival,survival=survival,solve=z,normalization_total=oneword+target+other+survival,residual_independent=float(res),conservative_solution_error_bound=float(res/eps)))
  fit=[x for x in frame if x['source']==source and x['fold']!=fold];ev=[x for x in frame if x['source']==source and x['fold']==fold];fg=sorted({x['folio_group'] for x in fit});eg=sorted({x['folio_group'] for x in ev});assert not set(fg)&set(eg);nonfirst=[x for x in fit if x['line_role']!='first']
  def cat(w):return 'M' if len(w)>1 and w[-1]=='m' else 'O'
  g={c:sum(cat(x['token'])==c for x in nonfirst) for c in ['M','O']};roles={role:{c:sum(x['line_role']==role and cat(x['token'])==c for x in nonfirst) for c in ['M','O']} for role in ['interior','last']};counts=dict(global_counts=g,role_counts=roles,probability_rows=dict(GLOBAL=1,LINE=3),smoothing=dict(global_alpha=.5,role_strength=20));compare(load(out/f'choices_{source}_{fold}.json'),dict(source=source,fold=fold,fitting_groups=fg,evaluation_groups=eg,counts=counts));pg=(g['M']+.5)/(g['M']+g['O']+1);p_role={role:dict(GLOBAL=pg,LINE=(c['M']+20*pg)/(c['M']+c['O']+20)) for role,c in roles.items()};old=readgz(f'results/E046/v1/scores_{source}_ALL_EVA_{fold}.jsonl.gz');new=readgz(out/f'scores_{source}_{fold}.jsonl.gz');assert len(ev)==len(old)==len(new)
  for source_row,base,actual in zip(ev,old,new):
   assert source_row['id']==base['id'];w=base['token'];context='^^';prob=[]
   for c in w+'$':prob.append(dist(context)[symbols.index(c)]);context=context[-1]+c
   compare(prob,base['baseline_probabilities_including_eos']);vectors+=1;close(-math.fsum(math.log2(p) for p in prob),base['losses']['Q']);group=cat(w);normal=z if group=='M' else 1-z;loss=dict(base['losses']);q=pi=None
   if base['line_role']=='first':loss.update(M_GLOBAL=loss['Q'],M_LINE=loss['Q'])
   else:
    q=p_role[base['line_role']];pi={k:p if group=='M' else 1-p for k,p in q.items()}
    for k,p in pi.items():loss['M_'+k]=loss['Q']-math.log(p/normal,2)
   wanted=dict(id=base['id'],source=base['source'],fold=base['fold'],folio_group=base['folio_group'],locus_id=base['locus_id'],token_index=base['token_index'],token=base['token'],line_role=base['line_role'],category=group,normalizer=normal,q_M=q,actual_choice=pi,losses=loss);compare(wanted,actual);all_scores[source].append(wanted)
for source,rows in all_scores.items():
 groups=defaultdict(list)
 for row in rows:groups[row['folio_group']].append(row)
 folios=[]
 for group,rr in sorted(groups.items()):
  nc=sum(len(x['token']) for x in rr);bits={m:math.fsum(x['losses'][m] for x in rr) for m in MODELS};folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=nc,bits=bits,bpc={m:b/nc for m,b in bits.items()}))
 means={m:math.fsum(f['bpc'][m] for f in folios)/len(folios) for m in MODELS};folds={str(i):{m:math.fsum(f['bpc'][m] for f in folios if f['fold']==i)/sum(f['fold']==i for f in folios) for m in MODELS} for i in range(5)};contrasts={}
 for a,b in PAIRS:
  subsets={}
  for kind in ['first','M_nonfirst','O_nonfirst']:
   chosen=[x for x in rows if (x['line_role']=='first' if kind=='first' else x['line_role']!='first' and x['category']==kind[0])];subsets[kind]=dict(tokens=len(chosen),saved_bits=math.fsum(x['losses'][a]-x['losses'][b] for x in chosen))
  contrasts[a+'->'+b]=dict(mean_folio_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in folds.values()),negative_folds=[int(i) for i,f in folds.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in folios if f['bpc'][a]<f['bpc'][b]],per_folio_saved_bits=[dict(folio_group=f['folio_group'],saved_bits=f['bits'][a]-f['bits'][b]) for f in folios],subsets=subsets)
 chars=sum(f['characters'] for f in folios);wanted=dict(tokens=len(rows),characters=chars,folio_count=len(folios),folios=folios,mean_folio_bpc=means,weighted_bpc={m:math.fsum(f['bits'][m] for f in folios)/chars for m in MODELS},bits_per_token={m:math.fsum(f['bits'][m] for f in folios)/len(rows) for m in MODELS},fold_mean_folio_bpc=folds,contrasts=contrasts);compare(wanted,r['configurations'][source])
layout={};pair={};generic={}
for source,c in r['configurations'].items():
 x=c['contrasts'];layout[source]=dict(Q_gain_positive=x['Q->M_LINE']['mean_folio_gain']>0,GLOBAL_gain_positive=x['M_GLOBAL->M_LINE']['mean_folio_gain']>0,GLOBAL_four_folds=x['M_GLOBAL->M_LINE']['positive_folds']>=4)
for rel in ['RM','LM','IIN_M']:
 pair[rel]={s:dict(mean_gain_positive=c['contrasts'][rel+'_LINE->M_LINE']['mean_folio_gain']<0,four_folds=len(c['contrasts'][rel+'_LINE->M_LINE']['negative_folds'])>=4) for s,c in r['configurations'].items()};generic[rel]={s:dict(mean_gain_positive=c['contrasts'][rel+'_LINE->M_LINE']['mean_folio_gain']>0,four_folds=c['contrasts'][rel+'_LINE->M_LINE']['positive_folds']>=4) for s,c in r['configurations'].items()}
assert r['decisions']==dict(layout_source_gates=layout,general_layout_success=all(all(v.values()) for v in layout.values()),pair_source_gates=pair,pair_specific_success={rel:all(all(v.values()) for v in ss.values()) for rel,ss in pair.items()},generic_source_gates=generic,generic_dominance=all(all(all(v.values()) for v in ss.values()) for ss in generic.values()))
p=subprocess.run([sys.executable,'-m','unittest','tests.test_unpaired_m','tests.test_word_termination'],cwd=ROOT,capture_output=True,text=True);assert p.returncode==0,p.stdout+p.stderr;(out/'scientific_tests.log').write_text(p.stdout+p.stderr,encoding='utf-8');assert not (out/'forward_bounds.json').exists();dump(out/'forward_bounds.json',dict(status='pass',bounds=bounds));v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),normalizers=len(bounds),probability_vectors_recomputed=vectors,new_scores=sum(map(len,all_scores.values())),numeric_checks=checks,scientific_tests=24,maximum_forward_survival=max(x['survival'] for x in bounds),maximum_forward_iterations=max(x['iterations'] for x in bounds),verifier_sha256=sha('tools/verify_unpaired_m.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)

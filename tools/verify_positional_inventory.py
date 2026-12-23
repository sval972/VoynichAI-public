"""Independent E030 count reconstruction; no new model or corpus selection."""
import gzip,hashlib,json,math,subprocess,sys,time
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'results/E030/v1'
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with (ROOT/p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def gz(p):
 with gzip.open(ROOT/p,'rt',encoding='utf-8') as f:return [json.loads(s) for s in f]
def close(a,b):
 if a is None or b is None:assert a is b,(a,b)
 else:assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-13),(a,b)
def fraction(a,b):return float(Fraction(a,b)) if b else None

def main():
 start=time.perf_counter();r=load(BASE/'results.json');assert r['status']=='complete'
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(BASE/p)==h,p
 old_seals=0
 for p in sorted((ROOT/'results').glob('E*/report_artifact_manifest.json'))+[ROOT/'results/LR001/report_artifact_manifest.json']:
  for f,h in load(p)['hashes'].items():assert sha(f)==h,f;old_seals+=1
 reg=load('data/metadata/E030_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and not reg['native_E030_outcomes_inspected']
 rows=gz(BASE/'records.jsonl.gz');views=defaultdict(dict)
 split=load('data/metadata/folio_split.json');native={}
 with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
  for s in f:
   x=json.loads(s)
   if x['split']=='train' and x['source_id'] in ('IT','ZL'):native[x['source_id'],x['locus_id']]=x
 old={(x['view'],x['locus_id']):x for x in gz('results/E008/v1/converted_loci.jsonl.gz')}
 for x in rows:
  v=x['view'];l=x['locus_id'];assert l not in views[v];views[v][l]=x
  src,pol=v.split('|');n=native[src,l];saved=old[v,l]
  assert x['split']=='train' and split[x['folio_group']]['split']=='train' and x['page'] in split[x['folio_group']]['pages']
  for k in ('tokens','units','spans','folio_group','source_sha256','source_line_start','source_line_end'):assert x[k]==saved[k],(v,l,k)
  for k in ('paragraph_end','paragraph_start','locus_type','locator','page'):assert x[k]==n[k],(v,l,k)
  assert x['paragraph_end']==('<$>' in n['raw_text']) and x['paragraph_start']==('<%>' in n['raw_text'])
  if pol=='strict-v1':tokens=n['strict_tokens']
  else:
   text=n['segments'][0]
   for b,part in zip(n['boundaries'],n['segments'][1:]):text+=('' if pol=='uncertain-join-v1' and b=='uncertain' else '.')+part
   tokens=text.split('.')
  assert tokens==x['tokens'] and len(tokens)>=3
 assert len(rows)==len(old)
 eligibility=gz(BASE/'eligibility.jsonl.gz');olde={(x['view'],x['locus_id']):x for x in gz('results/E008/v1/eligibility.jsonl.gz')}
 assert len(eligibility)==len(olde)
 for e in eligibility:
  o=olde[e['view'],e['locus_id']]
  assert (e['eligible'],e['reasons'],e['folio_group'])==(o['eligible'],o['exclusions'],o['folio_group'])
  src=e['view'].split('|')[0];assert e['uncertain_boundaries']==native[src,e['locus_id']]['boundaries'].count('uncertain')
  assert e['eligible']==(e['locus_id'] in views[e['view']])
 for view,cov in r['coverage'].items():
  ee=[e for e in eligibility if e['view']==view]
  assert cov==dict(training_loci=len(ee),eligible_loci=sum(e['eligible'] for e in ee),exclusion_reasons=dict(Counter(t for e in ee for t in e['reasons'])),eligible_uncertain_loci=sum(e['eligible'] and e['uncertain_boundaries']>0 for e in ee))
 memberships=load(BASE/'memberships.json');assert len(memberships)==16 and len(r['configurations'])==32
 for name,keys in memberships.items():
  src,policy,cohort=name.split('|');v=src+'|'+policy
  if cohort=='native':expected=set(views[v])
  elif cohort=='witness_matched':expected=set(views['IT|'+policy])&set(views['ZL|'+policy])
  elif cohort=='spacing_matched':expected=set(views[src+'|uncertain-split-v1'])&set(views[src+'|uncertain-join-v1'])
  else:raise AssertionError(cohort)
  assert keys==sorted(expected),name
 cells=defaultdict(dict)
 for x in gz(BASE/'cells.jsonl.gz'):
  key=(x['unit'],x['word_role'],x['line_role'],x['paragraph_role']);assert key not in cells[x['configuration']]
  cells[x['configuration']][key]=(x['occurrences'],x['types'],x['folios'])
 folios=defaultdict(Counter)
 for x in gz(BASE/'folio_counts.jsonl.gz'):
  key=x['unit'],x['folio_group'];assert key not in folios[x['configuration']]
  folios[x['configuration']][key]=x['occurrences']
 maps=load('results/E008/v1/mapping_inventory.json')
 unit_checks=cell_checks=position_checks=0
 expected_rm=[]
 for name,stat in r['configurations'].items():
  src,policy,cohort,rep=name.split('|');view=src+'|'+policy
  selected=[views[view][k] for k in memberships['|'.join((src,policy,cohort))]]
  alphabet=sorted('abcdefghijklmnopqrstuvxyz') if rep=='EVA' else sorted(x['code'] for x in maps[src]['scoped_rules'])
  assert [x['unit'] for x in stat['units']]==alphabet
  counts=Counter();types=defaultdict(set);groups=defaultdict(set);byunit=defaultdict(list);byfolio=Counter();lt=Counter();lu=Counter()
  for x in selected:
   for wi,word in enumerate(x['tokens']):
    lr='only' if len(x['tokens'])==1 else 'first' if wi==0 else 'last' if wi==len(x['tokens'])-1 else 'interior'
    pr='marked_end' if x['paragraph_end'] else 'unmarked_unknown';lt[lr]+=1
    sequence=list(word) if rep=='EVA' else x['units'][wi]
    for ci,u in enumerate(sequence):
     wr='singleton' if len(sequence)==1 else 'initial' if ci==0 else 'final' if ci==len(sequence)-1 else 'interior'
     key=(u,wr,lr,pr);counts[key]+=1;types[key].add(word);groups[key].add(x['folio_group']);byfolio[u,x['folio_group']]+=1;lu[lr]+=1
     byunit[u].append((wr,lr,pr,word,x['folio_group']))
     if cohort=='native' and rep=='EVA' and u in ('r','m'):expected_rm.append(dict(view=view,unit=u,word_role=wr,line_role=lr,paragraph_role=pr,token=word,folio_group=x['folio_group'],locus_id=x['locus_id'],token_index=wi,unit_index=ci))
  tokens=sum(lt.values());total=sum(counts.values());position_checks+=total
  assert (stat['loci'],stat['folios'],stat['tokens'],stat['unit_occurrences'])==(len(selected),len({x['folio_group'] for x in selected}),tokens,total)
  assert stat['line_token_opportunities']==dict(lt) and stat['line_unit_opportunities']==dict(lu)
  close(stat['background_final_fraction'],fraction(tokens,total));close(stat['background_line_final_token_fraction'],fraction(len(selected),tokens))
  assert len(cells[name])==len(alphabet)*32
  for key,value in cells[name].items():
   assert value==(counts[key],len(types[key]),len(groups[key])),(name,key);cell_checks+=1
  assert folios[name]==byfolio,name
  for st in stat['units']:
   u=st['unit'];ev=byunit[u];end=[e for e in ev if e[0] in ('final','singleton')];other=[e for e in ev if e[0] not in ('final','singleton')];n=len(ev);f=len(end);l=sum(e[1] in ('last','only') for e in end)
   uu={e[3] for e in ev};gg={e[4] for e in ev}
   expect=dict(occurrences=n,final=f,nonfinal=n-f,types=len(uu),final_types=len({e[3] for e in end}),nonfinal_types=len({e[3] for e in other}),folios=len(gg),final_folios=len({e[4] for e in end}),nonfinal_folios=len({e[4] for e in other}),line_final_final_count=l)
   for k,v in expect.items():assert st[k]==v,(name,u,k)
   floats=dict(max_folio_fraction=fraction(max(Counter(e[4] for e in ev).values(),default=0),n),p_final_given_unit=fraction(f,n),p_unit_given_final=fraction(f,tokens),final_enrichment=fraction(f*total,n*tokens),p_line_final_given_final=fraction(l,f),line_final_enrichment=fraction(l*tokens,f*len(selected)))
   for k,v in floats.items():close(st[k],v)
   label='insufficient_support' if n<50 or len(uu)<10 or len(gg)<5 else 'no_observed_nonfinal' if f==n else 'strong_final_preference' if 100*f>=95*n else 'end_enriched' if f*total>n*tokens else 'not_end_enriched'
   assert st['classification']==label
   for lr,z in st['line_roles'].items():
    a=[e for e in ev if e[1]==lr];b=sum(e[0] in ('final','singleton') for e in a)
    assert (z['occurrences'],z['final'])==(len(a),b)
    close(z['p_final_given_unit'],fraction(b,len(a)));close(z['p_unit_given_final'],fraction(b,lt[lr]))
   unit_checks+=1
  for pair in stat['rm_final_pair']:
   lr,pr=pair['line_role'],pair['paragraph_role'];vals={u:sum(counts[u,wr,lr,pr] for wr in ('final','singleton')) for u in ('r','m')}
   assert (pair['r_final'],pair['m_final'])==(vals['r'],vals['m']);close(pair['m_fraction'],fraction(vals['m'],sum(vals.values())))
 assert sorted(json.dumps(x,sort_keys=True) for x in expected_rm)==sorted(json.dumps(x,sort_keys=True) for x in gz(BASE/'rm_occurrences.jsonl.gz'))
 # Exact IT policy invariance is a consistency check, not extra evidence.
 for rep in ('EVA','STA'):
  for cohort in ('native','witness_matched'):
   if cohort=='native':assert r['configurations']['IT|strict-v1|'+cohort+'|'+rep]==r['configurations']['IT|uncertain-split-v1|'+cohort+'|'+rep]==r['configurations']['IT|uncertain-join-v1|'+cohort+'|'+rep]
 dest=BASE/'validation.json'
 if dest.exists():
  old=load(dest);assert old['result_sha256']==sha(BASE/'results.json');assert old['tests_sha256']==sha(BASE/'tests.txt')
  print('Repeat validation passed; original validation/test files preserved.');return
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_positional_inventory','tests.test_atomic_units','-v'],cwd=ROOT,capture_output=True,text=True,timeout=60)
 (BASE/'tests.txt').write_bytes((tests.stdout+tests.stderr).encode('utf-8'));assert tests.returncode==0,tests.stderr
 v=dict(status='pass',verified_utc=datetime.now(timezone.utc).isoformat(),result_sha256=sha(BASE/'results.json'),verifier_sha256=sha(Path(__file__)),tests_sha256=sha(BASE/'tests.txt'),configurations=32,unit_rows=unit_checks,complete_cells=cell_checks,position_events_across_overlapping_configs=position_checks,prior_seal_entries_checked=old_seals,source_records=len(rows),eligibility_records=len(eligibility),rm_occurrences=len(expected_rm),main_holdout_used=False,seconds=time.perf_counter()-start)
 dest.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(json.dumps(v))
if __name__=='__main__':main()

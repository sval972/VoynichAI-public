"""Independent reconstruction of E031 context support, bounds, and readiness."""
import json,gzip,hashlib,sys,time,subprocess,math
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));BASE=ROOT/'results/E031/v1'
from tools.verify_unit_audit import independent_encode

def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def gz(p):
 with gzip.open(ROOT/p,'rt',encoding='utf-8') as f:return [json.loads(s) for s in f]
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def div(a,b):return a/b if b else None
C=('interior_r','interior_m','last_r','last_m')
def main():
 start=time.perf_counter();r=load(BASE/'results.json');assert r['status']=='complete'
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(BASE/p)==h,p
 checks=0
 for p in sorted((ROOT/'results').glob('E*/report_artifact_manifest.json'))+[ROOT/'results/LR001/report_artifact_manifest.json']:
  for f,h in load(p)['hashes'].items():assert sha(f)==h,f;checks+=1
 reg=load('data/metadata/E031_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and not reg['new_context_outcomes_inspected']
 assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 records=gz('results/E030/v1/records.jsonl.gz');old=load('results/E030/v1/results.json')['configurations'];folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json')
 transforms=gz(BASE/'transformations.jsonl.gz');td={(t['source'],t['base']):t for t in transforms};assert len(td)==len(transforms)==r['transformations']
 maps=load('results/E008/v1/mapping_inventory.json');converted={};spans_checked=0
 for (source,base),t in td.items():
  rr=maps[source]['scoped_rules'];inverse={x['code']:x['spelling'] for x in rr};hyp=[]
  for suffix in ('r','m'):
   text=base+suffix;spans=independent_encode(text,rr);codes=[s['code'] for s in spans];assert ''.join(inverse[u] for u in codes)==text
   atom=spans[-1]['start']==len(text)-1 and inverse[codes[-1]]==suffix
   wanted=dict(hypothetical_token=text,units=codes,spans=spans,terminal_spelling=inverse[codes[-1]],terminal_standalone=atom)
   assert t['variants'][suffix]==wanted,(source,base,suffix);hyp.append(wanted);spans_checked+=len(spans)
  good=all(x['terminal_standalone'] for x in hyp) and hyp[0]['units'][:-1]==hyp[1]['units'][:-1]
  assert t['standalone_compatible']==good;converted[source,base]=good
 candidates=gz(BASE/'candidates.jsonl.gz');actual={e['id']:e for e in candidates};assert len(actual)==len(candidates)==r['candidate_count']
 expected={}
 for row in records:
  assert row['split']=='train' and split[row['folio_group']]['split']=='train'
  for i,word in enumerate(row['tokens']):
   if word[-1] not in ('r','m'):continue
   source=row['view'].split('|')[0];base=word[:-1];identifier=f"{row['view']}|{row['locus_id']}|{i}"
   role='first' if i==0 else 'last' if i==len(row['tokens'])-1 else 'interior'
   assert len(row['tokens'])>=3
   reasons=(['empty_base'] if not base else [])+(['first_or_only_position'] if role=='first' else [])
   target=dict(id=identifier,view=row['view'],source=source,locus_id=row['locus_id'],token_index=i,folio_group=row['folio_group'],fold=folds[row['folio_group']],token=word,base=base,ending=word[-1],line_role=role,paragraph_role='marked_end' if row['paragraph_end'] else 'unmarked_unknown',sta_units=row['units'][i],sta_spans=row['spans'][i],standalone_compatible=converted[source,base],comparison_eligible=bool(base) and role in ('interior','last'),exclusions=reasons)
   assert actual[identifier]==target;expected[identifier]=target
 assert set(expected)==set(actual)
 assert set(td)=={(e['source'],e['base']) for e in candidates}
 for view,n in Counter(e['view'] for e in candidates).items():assert n==sum(z['final'] for z in old[view+'|native|EVA']['units'] if z['unit'] in ('r','m'))
 memberships=load(BASE/'candidate_memberships.json');locus_members=load('results/E030/v1/memberships.json')
 assert len(memberships)==len(locus_members)==16
 for cohort,ids in memberships.items():
  view='|'.join(cohort.split('|')[:2]);loci=set(locus_members[cohort])
  wanted={e['id'] for e in candidates if e['view']==view and e['locus_id'] in loci}
  assert len(ids)==len(set(ids)) and set(ids)==wanted
 strata=defaultdict(dict)
 for s in gz(BASE/'strata.jsonl.gz'):
  key=tuple(s['context']);assert key not in strata[s['configuration']];strata[s['configuration']][key]=s
 assert sum(map(len,strata.values()))==r['stratum_rows'];assert len(r['configurations'])==128
 tables=0;total_ids=0
 for config,out in r['configurations'].items():
  source,policy,cohort,panel,scope=config.split('|');all_events=[expected[i] for i in memberships['|'.join((source,policy,cohort))]]
  pool=[e for e in all_events if e['comparison_eligible']];chosen=[e for e in pool if panel=='ALL_EVA' or e['standalone_compatible']]
  grouping=defaultdict(list)
  for e in chosen:
   key=[e['base']]
   if scope in ('BASE_FOLIO','BASE_FOLIO_PARAGRAPH'):key.append(e['folio_group'])
   if scope in ('BASE_PARAGRAPH','BASE_FOLIO_PARAGRAPH'):key.append(e['paragraph_role'])
   grouping[tuple(key)].append(e)
  assert set(grouping)==set(strata[config]);vary=[];variable_groups=[];four=0
  for key,ev in grouping.items():
   got=strata[config][key];cnt=Counter(e['line_role']+'_'+e['ending'] for e in ev);cc={c:cnt[c] for c in C};assert got['counts']==cc
   ni=cc['interior_r']+cc['interior_m'];nl=cc['last_r']+cc['last_m'];nm=cc['interior_m']+cc['last_m']
   feasible=[x for x in range(nl+1) if 0<=nm-x<=ni];assert feasible
   isvar=len(feasible)>1;allfour=all(cc[c]>0 for c in C)
   assert (got['last_m_min'],got['last_m_max'],got['feasible_tables'],got['variable'],got['all_four_positive'])==(feasible[0],feasible[-1],len(feasible),isvar,allfour)
   assert got['occurrences']==len(ev) and got['occurrence_ids']==sorted(e['id'] for e in ev)
   assert got['folios']==sorted({e['folio_group'] for e in ev}) and got['folds']==sorted({e['fold'] for e in ev}) and got['surface_types']==sorted({e['token'] for e in ev})
   if isvar:vary.extend(ev);variable_groups.append(len(ev))
   four+=allfour;tables+=1;total_ids+=len(ev)
  n=len(vary);bases=Counter(e['base'] for e in vary);folios=Counter(e['folio_group'] for e in vary);counts={c:sum(e['line_role']+'_'+e['ending']==c for e in vary) for c in C}
  fd={str(f):{c:sum(e['fold']==f and e['line_role']+'_'+e['ending']==c for e in vary) for c in C} for f in range(5)}
  mixed=[]
  for f,c in fd.items():
   if c['interior_r']+c['last_r'] and c['interior_m']+c['last_m'] and c['interior_r']+c['interior_m'] and c['last_r']+c['last_m']:mixed.append(f)
  end={x:sum(e['ending']==x for e in vary) for x in ('r','m')};pos={x:sum(e['line_role']==x for e in vary) for x in ('interior','last')}
  mb=div(max(bases.values(),default=0),n);mf=div(max(folios.values(),default=0),n)
  gate=dict(occurrences_100=n>=100,bases_5=len(bases)>=5,folios_10=len(folios)>=10,r_20=end['r']>=20,m_20=end['m']>=20,interior_20=pos['interior']>=20,last_20=pos['last']>=20,mixed_folds_3=len(mixed)>=3,max_base_half=mb is not None and mb<=.5,max_folio_half=mf is not None and mf<=.5)
  want=dict(all_final_rm_tokens=len(all_events),exclusion_reasons=dict(Counter(reason for e in all_events for reason in e['exclusions'])),comparison_pool=len(pool),panel_occurrences=len(chosen),panel_excluded=len(pool)-len(chosen),strata=len(grouping),variable_strata=len(variable_groups),all_four_positive_strata=four,variable_occurrences=n,nonvariable_occurrences=len(chosen)-n,variable_fraction_panel=div(n,len(chosen)),variable_fraction_all_eva=div(n,len(pool)),variable_bases=len(bases),variable_folios=len(folios),variable_counts=counts,variable_endings=end,variable_positions=pos,fold_counts=fd,mixed_folds=mixed,maximum_base_fraction=mb,maximum_folio_fraction=mf,maximum_stratum_fraction=div(max(variable_groups,default=0),n),base_contributions=dict(sorted(bases.items())),folio_contributions=dict(sorted(folios.items())),gates=gate,ready=all(gate.values()))
  assert out==want,config
 pri={s+'|'+p:r['configurations'][s+'|strict-v1|witness_matched|'+p+'|BASE_FOLIO']['ready'] for s in ('ZL','IT') for p in ('ALL_EVA','STA_STANDALONE')}
 assert r['decision']['primary_configurations']==pri
 surface=all(pri[s+'|ALL_EVA'] for s in ('ZL','IT'));standalone=surface and all(pri[s+'|STA_STANDALONE'] for s in ('ZL','IT'))
 assert r['decision']['surface_model_design_ready']==surface and r['decision']['standalone_unit_model_design_ready']==standalone
 dest=BASE/'validation.json'
 if dest.exists():
  old=load(dest);assert old['result_sha256']==sha(BASE/'results.json') and old['tests_sha256']==sha(BASE/'tests.txt');print('Repeat passed; original validation files preserved.');return
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_final_variant_support','tests.test_atomic_units','-v'],cwd=ROOT,capture_output=True,text=True,timeout=60)
 (BASE/'tests.txt').write_bytes((tests.stdout+tests.stderr).encode('utf-8'));assert tests.returncode==0,tests.stderr
 val=dict(status='pass',verified_utc=datetime.now(timezone.utc).isoformat(),result_sha256=sha(BASE/'results.json'),verifier_sha256=sha(Path(__file__)),tests_sha256=sha(BASE/'tests.txt'),configurations=128,candidates=len(expected),transformations=len(transforms),independent_spans=spans_checked,strata=tables,overlapping_membership_entries=total_ids,prior_seal_entries=checks,main_holdout_used=False,seconds=time.perf_counter()-start)
 dest.write_text(json.dumps(val,indent=2)+'\n',encoding='utf-8');print(json.dumps(val))
if __name__=='__main__':main()

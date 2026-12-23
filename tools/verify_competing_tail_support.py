"""E044 independent span, event, group and ambiguity reconstruction."""
import sys,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
REL={'RM':('r','m'),'LM':('l','m'),'IIN_M':('iin','m'),'IIN_IM':('iin','im'),'IIIN_IM':('iiin','im'),'YG':('y','g')}
out=ROOT/'results/E044/v1';r=load(out/'results.json');reg=load('data/metadata/E044_preregistration.json');prior=prior_checks();assert r['status']=='complete';assert sha(reg['protocol'])==reg['sha256']==r['provenance']['protocol_sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<r['provenance']['created_utc']<r['created_utc'];assert not r['provenance']['main_holdout_used']
for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
maps=load('results/E008/v1/mapping_inventory.json');trans=readgz(out/'transformations.jsonl.gz');td={};spans_checked=0
for t in trans:
 source,rel,base=t['source'],t['relation'],t['base'];key=source,rel,base;assert key not in td;wanted=[]
 for suffix in REL[rel]:
  text=base+suffix;spans=independent_encode(text,maps[source]['scoped_rules']);units=[s['code'] for s in spans];inv={q['code']:q['spelling'] for q in maps[source]['scoped_rules']};assert ''.join(inv[u] for u in units)==text;cut=len(base);boundary=cut in {0,*[s['end'] for s in spans]};prefix=[s['code'] for s in spans if s['end']<=cut];wanted.append(dict(tail=suffix,hypothetical_token=text,units=units,spans=spans,cut=cut,boundary=boundary,prefix_units=prefix));spans_checked+=len(spans)
 compatible=wanted[0]['boundary'] and wanted[1]['boundary'] and wanted[0]['prefix_units']==wanted[1]['prefix_units'];assert t==dict(source=source,relation=rel,base=base,variants=wanted,boundary_compatible=compatible);td[key]=t
members=load('results/E030/v1/memberships.json');split=load('data/metadata/folio_split.json');expected=[];seen=Counter()
for row in readgz('results/E030/v1/records.jsonl.gz'):
 source=row['view'].split('|')[0]
 if row['view']!=source+'|strict-v1' or row['locus_id'] not in set(members[source+'|strict-v1|witness_matched']):continue
 assert row['split']=='train' and split[row['folio_group']]['split']=='train' and row['page'] in split[row['folio_group']]['pages'];assert row['locus_type'] in ['P0','P1'] and len(row['tokens'])>=3;seen[source]+=1
 for i,word in enumerate(row['tokens']):
  role='first' if i==0 else 'last' if i==len(row['tokens'])-1 else 'interior';oid=row['view']+'|'+row['locus_id']+'|'+str(i)
  for rel,(left,right) in REL.items():
   for side,suffix,other in [('A',left,right),('B',right,left)]:
    if word[-len(suffix):]!=suffix:continue
    base=word[:len(word)-len(suffix)];t=td[source,rel,base];n=0 if side=='A' else 1;assert t['variants'][n]['units']==row['units'][i] and t['variants'][n]['spans']==row['spans'][i];reasons=(['empty_base'] if base=='' else [])+(['first_position'] if i==0 else [])
    expected.append(dict(id=oid+'|'+rel+'|'+str(n),occurrence_id=oid,source=source,view=row['view'],relation=rel,side=side,tail=suffix,base=base,token=word,counterpart=base+other,locus_id=row['locus_id'],page=row['page'],folio_group=row['folio_group'],token_index=i,line_role=role,line_words=len(row['tokens']),paragraph_end=row['paragraph_end'],paragraph_start=row['paragraph_start'],source_sha256=row['source_sha256'],boundary_compatible=t['boundary_compatible'],eligible=not reasons,exclusions=reasons))
assert dict(seen)==r['source_loci'];events=readgz(out/'events.jsonl.gz');assert expected==events and len({x['id'] for x in events})==len(events)==r['candidate_matches'];assert len(td)==r['transformation_fixtures'] and set(td)=={(x['source'],x['relation'],x['base']) for x in events}
strata=readgz(out/'strata.jsonl.gz');sd={s['id']:s for s in strata};assert len(sd)==len(strata)==r['stratum_rows'];reconstructed_strata={};config_ids={};panels=['ALL_EVA','STA_BOUNDARY']
for config,stats in r['configurations'].items():
 source,relation,panel=config.split('|');all_events=[x for x in events if x['source']==source and x['relation']==relation];eligible=[x for x in all_events if x['eligible']];selected=[x for x in eligible if panel=='ALL_EVA' or x['boundary_compatible']];groups=defaultdict(list)
 for x in selected:groups[x['base'],x['folio_group']].append(x)
 paired=[];contrast=[];cn=pn=0
 for (base,folio),g in groups.items():
  counts=Counter(x['line_role']+'_'+x['side'] for x in g);cells={p+'_'+s:counts[p+'_'+s] for p in ['interior','last'] for s in ['A','B']};hasboth=(counts['interior_A']+counts['last_A']>0 and counts['interior_B']+counts['last_B']>0);bothpositions=(counts['interior_A']+counts['interior_B']>0 and counts['last_A']+counts['last_B']>0);good=hasboth and bothpositions;sid='|'.join([source,relation,panel,base,folio]);s=dict(id=sid,source=source,relation=relation,panel=panel,base=base,folio_group=folio,counts=cells,occurrences=len(g),paired=hasboth,contrast=good,occurrence_ids={side:sorted(x['id'] for x in g if x['side']==side) for side in ['A','B']});assert s==sd[sid];reconstructed_strata[sid]=s
  if hasboth:paired+=g;pn+=1
  if good:contrast+=g;cn+=1
 b=Counter(x['base'] for x in contrast);f=Counter(x['folio_group'] for x in contrast);e=Counter(x['side'] for x in contrast);c=Counter(x['line_role']+'_'+x['side'] for x in contrast);n=len(contrast);gates=dict(contrast_groups_5=cn>=5,bases_3=len(b)>=3,folios_3=len(f)>=3,A_5=e['A']>=5,B_5=e['B']>=5)
 want=dict(candidate_matches=len(all_events),exclusion_reasons=dict(Counter(q for x in all_events for q in x['exclusions'])),eligible_matches=len(eligible),panel_matches=len(selected),unit_boundary_excluded=len(eligible)-len(selected),occupied_groups=len(groups),paired_groups=pn,paired_occurrences=len(paired),contrast_groups=cn,contrast_occurrences=n,contrast_bases=len(b),contrast_folios=len(f),contrast_endpoints={x:e[x] for x in ['A','B']},contrast_cells={p+'_'+s:c[p+'_'+s] for p in ['interior','last'] for s in ['A','B']},base_contributions=dict(b),folio_contributions=dict(f),maximum_base_share=max(b.values())/n if n else None,maximum_folio_share=max(f.values())/n if n else None,gates=gates,case_ready=all(gates.values()));assert want==stats,config
 config_ids[config]={x['id'] for x in selected}
assert reconstructed_strata==sd
amb=readgz(out/'ambiguity.jsonl.gz');assert len(amb)==r['ambiguity_rows'];actual={(x['source'],x['panel'],x['occurrence_id']):x for x in amb};assert len(actual)==len(amb);wanted_amb={}
for source in ['ZL','IT']:
 for panel in panels:
  pool=defaultdict(list)
  for x in events:
   if x['source']==source and x['eligible'] and (panel=='ALL_EVA' or x['boundary_compatible']):pool[x['occurrence_id']].append(x)
  rows=[]
  for oid,group in pool.items():
   proposals=[]
   for x in group:
    sid='|'.join([source,x['relation'],panel,x['base'],x['folio_group']]);opposite='B' if x['side']=='A' else 'A';count=len(sd[sid]['occurrence_ids'][opposite])
    if count:proposals.append(dict(relation=x['relation'],base=x['base'],counterpart=x['counterpart'],opposite_occurrences=count,stratum_id=sid))
   words=sorted(set(p['counterpart'] for p in proposals));e=group[0];row=dict(occurrence_id=oid,source=source,panel=panel,token=e['token'],folio_group=e['folio_group'],locus_id=e['locus_id'],token_index=e['token_index'],line_role=e['line_role'],supported_families=len(set(p['relation'] for p in proposals)),distinct_counterparts=len(words),counterpart_spellings=words,proposals=sorted(proposals,key=lambda p:(p['relation'],p['base'])));wanted_amb[source,panel,oid]=row;rows.append(row)
  counts=Counter('0' if x['distinct_counterparts']==0 else '1' if x['distinct_counterparts']==1 else '>1' for x in rows);assert r['ambiguity'][source+'|'+panel]==dict(unique_eligible_endpoints=len(rows),distinct_counterpart_histogram={k:counts[k] for k in ['0','1','>1']},supported_family_histogram={str(k):v for k,v in Counter(x['supported_families'] for x in rows).items()})
assert wanted_amb==actual
agreement=load(out/'witness_agreement.json')
for key,a in agreement.items():
 relation,panel,kind=key.split('|');sets={source:{(x['base'],x['folio_group']) for x in strata if x['source']==source and x['relation']==relation and x['panel']==panel and x[kind]} for source in ['ZL','IT']};assert a==dict(both=[list(x) for x in sorted(sets['ZL']&sets['IT'])],ZL_only=[list(x) for x in sorted(sets['ZL']-sets['IT'])],IT_only=[list(x) for x in sorted(sets['IT']-sets['ZL'])])
for relation,decision in r['decision'].items():assert decision==dict(surface_case_ready=all(r['configurations'][s+'|'+relation+'|ALL_EVA']['case_ready'] for s in ['ZL','IT']),canonical_case_ready=all(r['configurations'][s+'|'+relation+'|'+p]['case_ready'] for s in ['ZL','IT'] for p in panels))
old=load('results/E031/v1/results.json')['configurations']
for source in ['ZL','IT']:
 for panel,oldpanel in [('ALL_EVA','ALL_EVA'),('STA_BOUNDARY','STA_STANDALONE')]:
  new=r['configurations'][source+'|RM|'+panel];v=old[source+'|strict-v1|witness_matched|'+oldpanel+'|BASE_FOLIO'];assert new['candidate_matches']==v['all_final_rm_tokens'] and new['eligible_matches']==v['comparison_pool'] and new['panel_matches']==v['panel_occurrences'] and new['contrast_occurrences']==v['variable_occurrences'];assert {k.replace('_A','_r').replace('_B','_m'):n for k,n in new['contrast_cells'].items()}==v['variable_counts']
p=subprocess.run([sys.executable,'-m','unittest','tests.test_terminal_correspondences','tests.test_atomic_units'],cwd=ROOT,capture_output=True,text=True);log=p.stdout+p.stderr;assert p.returncode==0,log;(out/'scientific_tests.log').write_text(log,encoding='utf-8')
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),candidate_rows=len(events),transformation_fixtures=len(trans),canonical_spans=spans_checked,stratum_rows=len(strata),ambiguity_rows=len(amb),configurations=len(r['configurations']),scientific_tests=17,old_RM_configuration_matches=4,verifier_sha256=sha('tools/verify_competing_tail_support.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)

"""E044 competing spelling correspondences; no identity or preferred mapping."""
from collections import Counter,defaultdict
RELATIONS={'RM':('r','m'),'LM':('l','m'),'IIN_M':('iin','m'),'IIN_IM':('iin','im'),'IIIN_IM':('iiin','im'),'YG':('y','g')}
PANELS=('ALL_EVA','STA_BOUNDARY')
def transform(base,tails,mapping):
 variants=[]
 for tail in tails:
  text=base+tail;units,spans=mapping.encode(text);assert mapping.decode(units)==text
  assert spans[0]['start']==0 and spans[-1]['end']==len(text) and all(a['end']==b['start'] for a,b in zip(spans,spans[1:]))
  cut=len(base);boundary=cut==0 or any(x['end']==cut for x in spans);prefix=[u for u,x in zip(units,spans) if x['end']<=cut]
  variants.append(dict(tail=tail,hypothetical_token=text,units=units,spans=spans,cut=cut,boundary=boundary,prefix_units=prefix))
 return dict(variants=variants,boundary_compatible=all(x['boundary'] for x in variants) and variants[0]['prefix_units']==variants[1]['prefix_units'])
def extract(records,maps):
 events=[];transforms={};seen=set()
 for row in records:
  if row['split']!='train':raise ValueError('Nontraining record')
  key=row['view'],row['locus_id'];assert key not in seen;seen.add(key)
  assert row['view'].endswith('|strict-v1') and len(row['tokens'])>=3 and len(row['tokens'])==len(row['units'])==len(row['spans']);source=row['view'].split('|')[0];mapping=maps[source]
  for ti,word in enumerate(row['tokens']):
   assert mapping.encode(word)==(row['units'][ti],row['spans'][ti]);role='first' if ti==0 else 'last' if ti==len(row['tokens'])-1 else 'interior';oid=f"{row['view']}|{row['locus_id']}|{ti}"
   for relation,tails in RELATIONS.items():
    for side,tail in enumerate(tails):
     if not word.endswith(tail):continue
     base=word[:-len(tail)];tk=source,relation,base
     if tk not in transforms:transforms[tk]=dict(source=source,relation=relation,base=base,**transform(base,tails,mapping))
     tr=transforms[tk];assert tr['variants'][side]['units']==row['units'][ti];reasons=[]
     if not base:reasons.append('empty_base')
     if role=='first':reasons.append('first_position')
     events.append(dict(id=oid+'|'+relation+'|'+str(side),occurrence_id=oid,source=source,view=row['view'],relation=relation,side='A' if side==0 else 'B',tail=tail,base=base,token=word,counterpart=base+tails[1-side],locus_id=row['locus_id'],page=row['page'],folio_group=row['folio_group'],token_index=ti,line_role=role,line_words=len(row['tokens']),paragraph_end=row['paragraph_end'],paragraph_start=row['paragraph_start'],source_sha256=row['source_sha256'],boundary_compatible=tr['boundary_compatible'],eligible=not reasons,exclusions=reasons))
 return events,[transforms[k] for k in sorted(transforms)]
def summarize(events,source,relation,panel):
 candidates=[e for e in events if e['source']==source and e['relation']==relation];pool=[e for e in candidates if e['eligible']];selected=[e for e in pool if panel=='ALL_EVA' or e['boundary_compatible']];groups=defaultdict(list)
 for e in selected:groups[e['base'],e['folio_group']].append(e)
 strata=[];contrast=[];paired=[]
 for (base,folio),rows in sorted(groups.items()):
  counts={role+'_'+side:sum(e['line_role']==role and e['side']==side for e in rows) for role in ['interior','last'] for side in ['A','B']};both_ends=all(any(e['side']==x for e in rows) for x in ['A','B']);both_pos=all(any(e['line_role']==x for e in rows) for x in ['interior','last']);iscontrast=both_ends and both_pos
  sid='|'.join([source,relation,panel,base,folio]);strata.append(dict(id=sid,source=source,relation=relation,panel=panel,base=base,folio_group=folio,counts=counts,occurrences=len(rows),paired=both_ends,contrast=iscontrast,occurrence_ids={side:sorted(e['id'] for e in rows if e['side']==side) for side in ['A','B']}))
  if both_ends:paired.extend(rows)
  if iscontrast:contrast.extend(rows)
 bc=Counter(e['base'] for e in contrast);fc=Counter(e['folio_group'] for e in contrast);ends=Counter(e['side'] for e in contrast);cells=Counter(e['line_role']+'_'+e['side'] for e in contrast);n=len(contrast)
 gates=dict(contrast_groups_5=sum(x['contrast'] for x in strata)>=5,bases_3=len(bc)>=3,folios_3=len(fc)>=3,A_5=ends['A']>=5,B_5=ends['B']>=5)
 stats=dict(candidate_matches=len(candidates),exclusion_reasons=dict(Counter(x for e in candidates for x in e['exclusions'])),eligible_matches=len(pool),panel_matches=len(selected),unit_boundary_excluded=len(pool)-len(selected),occupied_groups=len(strata),paired_groups=sum(x['paired'] for x in strata),paired_occurrences=len(paired),contrast_groups=sum(x['contrast'] for x in strata),contrast_occurrences=n,contrast_bases=len(bc),contrast_folios=len(fc),contrast_endpoints={x:ends[x] for x in ['A','B']},contrast_cells={r+'_'+x:cells[r+'_'+x] for r in ['interior','last'] for x in ['A','B']},base_contributions=dict(sorted(bc.items())),folio_contributions=dict(sorted(fc.items())),maximum_base_share=max(bc.values())/n if n else None,maximum_folio_share=max(fc.values())/n if n else None,gates=gates,case_ready=all(gates.values()))
 return stats,strata

def ambiguities(events,strata,source,panel):
 selected=[e for e in events if e['source']==source and e['eligible'] and (panel=='ALL_EVA' or e['boundary_compatible'])];groups={s['id']:s for s in strata if s['source']==source and s['panel']==panel};endpoints=defaultdict(list)
 for e in selected:endpoints[e['occurrence_id']].append(e)
 ledger=[]
 for oid,rows in sorted(endpoints.items()):
  proposals=[]
  for e in rows:
   sid='|'.join([source,e['relation'],panel,e['base'],e['folio_group']]);s=groups[sid];opposite='B' if e['side']=='A' else 'A';n=len(s['occurrence_ids'][opposite])
   if n:proposals.append(dict(relation=e['relation'],base=e['base'],counterpart=e['counterpart'],opposite_occurrences=n,stratum_id=sid))
  words=sorted({p['counterpart'] for p in proposals});first=rows[0];ledger.append(dict(occurrence_id=oid,source=source,panel=panel,token=first['token'],folio_group=first['folio_group'],locus_id=first['locus_id'],token_index=first['token_index'],line_role=first['line_role'],supported_families=len({p['relation'] for p in proposals}),distinct_counterparts=len(words),counterpart_spellings=words,proposals=sorted(proposals,key=lambda p:(p['relation'],p['base']))))
 hist=Counter('0' if r['distinct_counterparts']==0 else '1' if r['distinct_counterparts']==1 else '>1' for r in ledger)
 return dict(unique_eligible_endpoints=len(ledger),distinct_counterpart_histogram={k:hist[k] for k in ['0','1','>1']},supported_family_histogram=dict(sorted(Counter(r['supported_families'] for r in ledger).items()))),ledger

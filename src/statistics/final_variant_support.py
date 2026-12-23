"""E031 prospective support accounting; no fitted effects or decoding."""
from collections import Counter,defaultdict
SCOPES=('BASE','BASE_FOLIO','BASE_PARAGRAPH','BASE_FOLIO_PARAGRAPH')
PANELS=('ALL_EVA','STA_STANDALONE')
CELLS=('interior_r','interior_m','last_r','last_m')
def divided(a,b):return a/b if b else None

def transform(base,mapping):
    variants={}
    for ending in ('r','m'):
        text=base+ending;units,spans=mapping.encode(text)
        if mapping.decode(units)!=text:raise ValueError('Roundtrip failure')
        if spans[0]['start']!=0 or spans[-1]['end']!=len(text):raise ValueError('Bad span coverage')
        if any(a['end']!=b['start'] for a,b in zip(spans,spans[1:])):raise ValueError('Span gap')
        terminal=mapping.inverse[units[-1]]
        variants[ending]=dict(hypothetical_token=text,units=units,spans=spans,terminal_spelling=terminal,terminal_standalone=terminal==ending and spans[-1]['start']==len(text)-1)
    compatible=all(v['terminal_standalone'] for v in variants.values()) and variants['r']['units'][:-1]==variants['m']['units'][:-1]
    return dict(base=base,variants=variants,standalone_compatible=compatible)

def extract(records,maps,folds):
    events=[];transforms={};seen=set()
    for row in records:
        if row['split']!='train':raise ValueError('Nontraining input')
        key=row['view'],row['locus_id']
        if key in seen:raise ValueError('Duplicate source locus')
        seen.add(key);source=row['view'].split('|')[0]
        if len(row['tokens'])!=len(row['units']) or len(row['tokens'])!=len(row['spans']):raise ValueError('Unit alignment')
        if not isinstance(row['paragraph_end'],bool):raise ValueError('Missing paragraph flag')
        for ti,token in enumerate(row['tokens']):
            if not token:raise ValueError('Empty token')
            if token[-1] not in ('r','m'):continue
            base=token[:-1];tk=source,base
            if tk not in transforms:transforms[tk]=dict(source=source,**transform(base,maps[source]))
            units=row['units'][ti];spans=row['spans'][ti]
            assert units==transforms[tk]['variants'][token[-1]]['units']
            assert spans==transforms[tk]['variants'][token[-1]]['spans']
            role='only' if len(row['tokens'])==1 else 'first' if ti==0 else 'last' if ti==len(row['tokens'])-1 else 'interior'
            reasons=[]
            if not base:reasons.append('empty_base')
            if role not in ('interior','last'):reasons.append('first_or_only_position')
            events.append(dict(id=f"{row['view']}|{row['locus_id']}|{ti}",view=row['view'],source=source,locus_id=row['locus_id'],token_index=ti,folio_group=row['folio_group'],fold=folds[row['folio_group']],token=token,base=base,ending=token[-1],line_role=role,paragraph_role='marked_end' if row['paragraph_end'] else 'unmarked_unknown',sta_units=units,sta_spans=spans,standalone_compatible=transforms[tk]['standalone_compatible'],comparison_eligible=not reasons,exclusions=reasons))
    return events,[transforms[k] for k in sorted(transforms)]

def context(event,scope):
    if scope not in SCOPES:raise ValueError('Unknown scope')
    key=[event['base']]
    if 'FOLIO' in scope:key.append(event['folio_group'])
    if 'PARAGRAPH' in scope:key.append(event['paragraph_role'])
    return tuple(key)

def support(counts):
    if set(counts)!=set(CELLS) or any(not isinstance(x,int) or x<0 for x in counts.values()):raise ValueError('Bad support cells')
    ni=counts['interior_r']+counts['interior_m'];nl=counts['last_r']+counts['last_m'];nm=counts['interior_m']+counts['last_m']
    lo=max(0,nm-ni);hi=min(nm,nl)
    return dict(last_m_min=lo,last_m_max=hi,feasible_tables=hi-lo+1,variable=hi>lo,all_four_positive=all(counts.values()))

def summarize(events,panel,scope):
    if panel not in PANELS or scope not in SCOPES:raise ValueError('Unsupported panel/scope')
    pool=[e for e in events if e['comparison_eligible']]
    selected=[e for e in pool if panel=='ALL_EVA' or e['standalone_compatible']]
    grouped=defaultdict(list)
    for e in selected:
        if not e['base'] or e['line_role'] not in ('interior','last') or e['ending'] not in ('r','m'):raise ValueError('Malformed comparison event')
        grouped[context(e,scope)].append(e)
    strata=[];variable=[]
    for key,rows in sorted(grouped.items()):
        counts={c:sum(e['line_role']+'_'+e['ending']==c for e in rows) for c in CELLS};bounds=support(counts)
        strata.append(dict(context=list(key),counts=counts,**bounds,occurrences=len(rows),folios=sorted({e['folio_group'] for e in rows}),folds=sorted({e['fold'] for e in rows}),surface_types=sorted({e['token'] for e in rows}),occurrence_ids=sorted(e['id'] for e in rows)))
        if bounds['variable']:variable.extend(rows)
    bc=Counter(e['base'] for e in variable);gc=Counter(e['folio_group'] for e in variable);vc=Counter(e['line_role']+'_'+e['ending'] for e in variable)
    folded={str(f):{c:sum(e['fold']==f and e['line_role']+'_'+e['ending']==c for e in variable) for c in CELLS} for f in range(5)}
    usable_folds=[f for f,z in folded.items() if (z['interior_r']+z['last_r']>0 and z['interior_m']+z['last_m']>0 and z['interior_r']+z['interior_m']>0 and z['last_r']+z['last_m']>0)]
    n=len(variable);counts={c:vc[c] for c in CELLS}
    ends={'r':counts['interior_r']+counts['last_r'],'m':counts['interior_m']+counts['last_m']}
    roles={'interior':counts['interior_r']+counts['interior_m'],'last':counts['last_r']+counts['last_m']}
    mb=divided(max(bc.values(),default=0),n);mg=divided(max(gc.values(),default=0),n)
    gates=dict(occurrences_100=n>=100,bases_5=len(bc)>=5,folios_10=len(gc)>=10,r_20=ends['r']>=20,m_20=ends['m']>=20,interior_20=roles['interior']>=20,last_20=roles['last']>=20,mixed_folds_3=len(usable_folds)>=3,max_base_half=mb is not None and mb<=.5,max_folio_half=mg is not None and mg<=.5)
    summary=dict(all_final_rm_tokens=len(events),exclusion_reasons=dict(Counter(reason for e in events for reason in e['exclusions'])),comparison_pool=len(pool),panel_occurrences=len(selected),panel_excluded=len(pool)-len(selected),strata=len(strata),variable_strata=sum(s['variable'] for s in strata),all_four_positive_strata=sum(s['all_four_positive'] for s in strata),variable_occurrences=n,nonvariable_occurrences=len(selected)-n,variable_fraction_panel=divided(n,len(selected)),variable_fraction_all_eva=divided(n,len(pool)),variable_bases=len(bc),variable_folios=len(gc),variable_counts=counts,variable_endings=ends,variable_positions=roles,fold_counts=folded,mixed_folds=usable_folds,maximum_base_fraction=mb,maximum_folio_fraction=mg,maximum_stratum_fraction=divided(max((s['occurrences'] for s in strata if s['variable']),default=0),n),base_contributions=dict(sorted(bc.items())),folio_contributions=dict(sorted(gc.items())),gates=gates,ready=all(gates.values()))
    return summary,strata

"""Literal provider-layer pairs; no normalization, sandhi rule or semantic truth."""
from collections import Counter

def misc_layer(raw):
    if type(raw) is not str:raise ValueError('Literal MISC required')
    entries=[];malformed=[]
    if raw not in ('','_'):
        for index,item in enumerate(raw.split('|')):
            if '=' in item:key,value=item.split('=',1);valid=bool(key)
            else:key,value=item,None;valid=False
            entries.append(dict(index=index,raw=item,key=key,value=value,well_formed=valid))
            if not valid:malformed.append(index)
    u=[e for e in entries if e['key']=='Unsandhied'];reconstructed=[e for e in entries if e['key']=='UnsandhiedReconstructed']
    if len(u)>1:state='DUPLICATE_KEY'
    elif malformed:state='MALFORMED_MISC'
    elif not u:state='MISSING_KEY'
    elif u[0]['value']=='':state='EMPTY_VALUE'
    elif u[0]['value']=='_':state='UNDERSCORE_VALUE'
    else:state='EXACTLY_ONE_NONEMPTY'
    counts=Counter(e['key'] for e in entries)
    return dict(raw=raw,entries=entries,malformed_entry_indices=malformed,duplicate_keys=sorted(k for k,n in counts.items() if n>1),
        unsandhied_state=state,unsandhied_values=[e['value'] for e in u],usable_unsandhied=u[0]['value'] if state=='EXACTLY_ONE_NONEMPTY' else None,
        reconstruction_key_present=bool(reconstructed),reconstruction_entries=reconstructed,reconstruction_semantics='UNKNOWN_NOT_HARDENED')

def source_pairs(projection,case,source,source_hash,group,role):
    if role!='PRIOR_TRAIN':raise ValueError('Protected source role')
    words=[];pairs=[];dispositions=[]
    for block in projection['blocks']:
        b=block['block_ordinal'];base=dict(case=case,block_ordinal=b,source_path=source,source_sha256=source_hash,group_id=group,role=role)
        dispositions.append(dict(**base,status=block['status'],source_line_ordinals=block['source_line_ordinals']))
        if block['status']!='ACCEPTED_STRUCTURAL_FORM':continue
        byid={};source_rows={r['line_ordinal']:r for r in block['records']}
        for index,row in enumerate(block['records']):
            if row['kind']!='TOKEN':continue
            identifier=row['ids'][0]
            if identifier in byid:raise ValueError('Duplicate child identity')
            data=dict(**base,analysis_id=identifier,record_index=index,source_line_ordinal=row['line_ordinal'],FORM=row['fields'][1],misc=misc_layer(row['fields'][9]))
            byid[identifier]=data;words.append(data)
        for index,surface in enumerate(block['surface_tokens']):
            children=[]
            for identifier in surface['token_ids']:
                if identifier not in byid:raise ValueError('Missing child; never synthesize')
                children.append(byid[identifier])
            assert children
            parent=source_rows[surface['source_line_ordinal']];pm=misc_layer(parent['fields'][9])
            u=[r['misc']['usable_unsandhied'] for r in children];complete=all(value is not None for value in u)
            flagged=pm['reconstruction_key_present'] or any(r['misc']['reconstruction_key_present'] for r in children)
            pair_status='INCOMPLETE' if not complete else 'COMPLETE_RECONSTRUCTION_KEY_PRESENT' if flagged else 'COMPLETE_UNFLAGGED'
            joined=''.join(u) if complete else None;forms=[r['FORM'] for r in children]
            pairs.append(dict(**base,pair_id=f'{case}:{b}:{index}',surface_index=index,surface_kind=surface['kind'],parent_source_line_ordinal=surface['source_line_ordinal'],parent_FORM=surface['FORM'],parent_misc=pm,
                child_analysis_ids=surface['token_ids'],child_source_line_ordinals=[r['source_line_ordinal'] for r in children],child_FORM=forms,child_unsandhied_values=u,child_unsandhied_states=[r['misc']['unsandhied_state'] for r in children],
                child_reconstruction_key_present=[r['misc']['reconstruction_key_present'] for r in children],
                derived_concatenated_child_FORM=''.join(forms),derived_concatenated_unsandhied=joined,
                FORM_equals_concatenated_child_FORM=surface['FORM']==''.join(forms),FORM_equals_concatenated_unsandhied=surface['FORM']==joined if complete else None,
                complete_child_unsandhied=complete,any_reconstruction_key_present=flagged,status=pair_status,
                source_layer_agreement=block['comment_vs_reconstruction'],original_orthography_or_phonology_certified=False))
    return dict(words=words,pairs=pairs,dispositions=dispositions)

def summarize(words,pairs,dispositions):
    def counts(ww,pp,dd):
        keys=Counter(e['key'] for w in ww for e in w['misc']['entries'])
        bykind={}
        for kind in ('TOKEN','MWT'):
            selected=[p for p in pp if p['surface_kind']==kind]
            bykind[kind]=dict(tokens=len(selected),child_analysis_rows=sum(len(p['child_analysis_ids']) for p in selected),statuses=dict(sorted(Counter(p['status'] for p in selected).items())),
                child_FORM_equal=sum(p['FORM_equals_concatenated_child_FORM'] for p in selected),child_FORM_different=sum(not p['FORM_equals_concatenated_child_FORM'] for p in selected),
                complete_U_equal=sum(p['FORM_equals_concatenated_unsandhied'] is True for p in selected),complete_U_different=sum(p['FORM_equals_concatenated_unsandhied'] is False for p in selected))
        return dict(analysis_rows=len(ww),outer_tokens=len(pp),block_dispositions=dict(sorted(Counter(d['status'] for d in dd).items())),
            MISC_key_occurrences=dict(sorted(keys.items())),U_states=dict(sorted(Counter(w['misc']['unsandhied_state'] for w in ww).items())),
            analysis_rows_with_reconstruction_key=sum(w['misc']['reconstruction_key_present'] for w in ww),pair_statuses=dict(sorted(Counter(p['status'] for p in pp).items())),by_surface_kind=bykind,
            complete_unflagged_blocks=len({(p['case'],p['block_ordinal']) for p in pp if p['status']=='COMPLETE_UNFLAGGED'}))
    summary=counts(words,pairs,dispositions)
    cases=sorted({d['case'] for d in dispositions});groups=sorted({d['group_id'] for d in dispositions})
    summary.update(per_case={str(c):counts([w for w in words if w['case']==c],[p for p in pairs if p['case']==c],[d for d in dispositions if d['case']==c]) for c in cases},
        source_files=len(cases),source_groups=len(groups),groups_with_complete_unflagged=sorted({p['group_id'] for p in pairs if p['status']=='COMPLETE_UNFLAGGED'}),
        no_sandhi_causal_rule_or_language_claim=True,no_normalization_or_prior_change=True)
    return summary

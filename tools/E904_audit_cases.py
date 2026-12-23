"""Pure source/case/decision/count/gap audit; no producer or reference imports."""
def audit_cases(source,a):
    assert len(source)==len(a['roles'])==2
    assert a['class_order']==[361,362,363,364] and all(type(x)is int for x in a['class_order'])
    assert type(a['original_margin'])is float and a['original_margin']==1e-7 and a['physical_images']==4
    verification=[]
    for index,role in enumerate(a['roles']):
        assert type(role['original_model_role_index'])is int and role['original_model_role_index']==index
        cases=role['cases']
        assert len(role['full_menu_baseline'])==8
        for k,baseline in enumerate(role['full_menu_baseline']):
            assert baseline['source_row_index']==k and baseline['source_truth']==a['class_order'][k%4] and baseline['condition']==('RAW'if k<4 else'MASKED') and baseline['full_menu_correct_and_accepted']is True
        assert [g['metric']for g in role['confidence_gaps']]==['max_cosine','margin']
        assert len(cases)==32 and len({c['case_id'] for c in cases})==32
        assert {(c['omitted_label'],c['source_row_index']) for c in cases}=={(label,j) for label in a['class_order'] for j in range(8)}
        known,unknown=[],[]
        for c in cases:
            assert type(c['source_row_index'])is int and type(c['omitted_label'])is int and type(c['source_truth'])is int
            assert c['case_id']==f"role{index}/omit{c['omitted_label']}/row{c['source_row_index']}" and c['original_model_role_index']==index
            row=source[index]['F64']['rows'][c['source_row_index']]
            keep=[j for j,label in enumerate(a['class_order']) if label!=c['omitted_label']]
            labels=[a['class_order'][j] for j in keep]
            values=[row['scores'][j] for j in keep]
            r=c['rank']
            assert type(r['max_cosine'])is float and type(r['margin'])is float
            assert r['remaining_labels']==labels and len(r['remaining_scores'])==3
            assert all(float(x).hex()==float(y).hex() for x,y in zip(r['remaining_scores'],values))
            assert c['source_truth']==row['plate'] and c['condition']==row['condition']
            ordered=sorted(zip(labels,values),key=lambda x:(-float(x[1]),x[0]))
            top,second=float(ordered[0][1]),float(ordered[1][1])
            unique=sum(float(z)==top for z in values)==1
            margin=top-second
            accepted=unique and margin>1e-7
            assert r['ranked_labels']==[label for label,score in ordered]
            assert r['max_cosine']==top and r['margin']==margin and r['unique']is unique and r['accepted']is accepted
            assert r['selected_label']==(ordered[0][0] if unique else None)
            present=row['plate'] in labels
            assert r['truth_in_menu']is present and c['truth_status']==('KNOWN' if present else 'UNKNOWN')
            assert r['correct']is(accepted and r['selected_label']==row['plate'])
            (known if present else unknown).append(c)
        counts=dict(cases=32,KNOWN=len(known),UNKNOWN=len(unknown),
            known_correct=len([c for c in known if c['rank']['correct']]),
            known_incorrect=len([c for c in known if c['rank']['accepted'] and not c['rank']['correct']]),
            known_rejected=len([c for c in known if not c['rank']['accepted']]),
            unknown_accepted=len([c for c in unknown if c['rank']['accepted']]),
            unknown_rejected=len([c for c in unknown if not c['rank']['accepted']]))
        assert all(type(n)is int for n in role['counts'].values())
        assert counts==role['counts'] and (len(known),len(unknown))==(24,8)
        assert role['at_least_one_unknown_accepted']is(counts['unknown_accepted']>0)
        for gap in role['confidence_gaps']:
            metric=gap['metric']
            assert metric in ['max_cosine','margin']
            lo=min(c['rank'][metric] for c in known)
            hi=max(c['rank'][metric] for c in unknown)
            assert (gap['min_KNOWN'],gap['max_UNKNOWN'],gap['gap'])==(lo,hi,lo-hi)
            assert gap['retaining_all_known_rejecting_all_unknown_threshold_exists']is(hi<lo)
            assert gap['known_min_case_ids']==[c['case_id'] for c in known if c['rank'][metric]==lo]
            assert gap['unknown_max_case_ids']==[c['case_id'] for c in unknown if c['rank'][metric]==hi]
        verification.append(dict(original_model_role_index=index,cases_checked=32,
            source_remaining_F64_values_unchanged=True,counts_recomputed=True,confidence_gaps_recomputed=True))
    return verification

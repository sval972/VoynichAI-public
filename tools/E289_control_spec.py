def propose(fold,unit,counts):
    ranked=sorted([(spelling,n) for (u,spelling),n in counts.items() if u==unit and n>0],key=lambda r:(-r[1],r[0]));total=sum(n for spelling,n in ranked);eligible=bool(ranked) and total>=.1
    return dict(fold=fold,unit=unit,status='PROPOSED' if eligible else 'ABSTAIN',spelling=ranked[0][0] if eligible else None,total_expected_count=total,top_expected_count=ranked[0][1] if ranked else 0.,top_share=ranked[0][1]/total if total else None,alternatives=[dict(spelling=s,expected_count=n) for s,n in ranked],top_count_margin=ranked[0][1]-ranked[1][1] if len(ranked)>1 else None)

def summarize(assessment,proposals,old):
    variants=['FULL','REMOVE_UNIT_RULES'];lookup={(r['fold'],r['unit']):r for r in old};groups={}
    for variant in variants:
        groups[variant]={}
        for cohort in ['ALL','OLD_PROPOSED','OLD_ABSTAIN']:
            chosen=[r for r in assessment if r['variant']==variant and (cohort=='ALL' or lookup[r['fold'],r['unit']]['status']==cohort[4:])]
            groups[variant][cohort]=dict(entries=len(chosen),proposed=sum(r['status']=='PROPOSED' for r in chosen),matches=sum(r['proposal_in_annotation_inventory'] is True for r in chosen),abstained=sum(r['status']=='ABSTAIN' for r in chosen))
    match={(r['fold'],r['unit'],r['variant']):r['proposal_in_annotation_inventory'] is True for r in assessment};transitions={}
    for cohort in ['ALL','OLD_PROPOSED','OLD_ABSTAIN']:
        chosen=[r for r in old if cohort=='ALL' or r['status']==cohort[4:]];transitions[cohort]={}
        for a,b in [(False,False),(False,True),(True,False),(True,True)]:transitions[cohort][f'{int(a)}_to_{int(b)}']=sum(match[r['fold'],r['unit'],'FULL']==a and match[r['fold'],r['unit'],'REMOVE_UNIT_RULES']==b for r in chosen)
    full=groups['FULL'];remove=groups['REMOVE_UNIT_RULES'];pred=dict(complete_qualified_extraction_and_conservation_pending_audit=True,old_proposal_matches_gain_ge3=remove['OLD_PROPOSED']['matches']>=full['OLD_PROPOSED']['matches']+3,retains_full_proposal_count_minus5=remove['ALL']['proposed']>=full['ALL']['proposed']-5,old_abstain_new_matches_ge3=remove['OLD_ABSTAIN']['matches']>=3)
    margins={v:sum(r['variant']==v and r['status']=='PROPOSED' and r['top_count_margin'] is not None and r['top_count_margin']<1e-8 for r in proposals) for v in variants}
    return dict(groups=groups,match_transitions=transitions,predictions=pred,joint_descriptive_pass=all(pred.values()),proposal_top_count_margins_below_1e_minus8=margins)

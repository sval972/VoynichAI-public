def proposals_and_rules(fold,variant,units,counts):
    proposals=[];top1=[];top3=[]
    for unit in units:
        ranked=sorted([(s,n) for (u,s),n in counts.items() if u==unit and n>0],key=lambda r:(-r[1],r[0]));total=sum(n for s,n in ranked);eligible=bool(ranked) and total>=.1
        proposals.append(dict(fold=fold,variant=variant,unit=unit,status='PROPOSED' if eligible else 'ABSTAIN',spelling=ranked[0][0] if eligible else None,total_expected_count=total,alternatives=[dict(spelling=s,expected_count=n) for s,n in ranked],top_count_margin=ranked[0][1]-ranked[1][1] if len(ranked)>1 else None))
        if eligible:
            for rank,(spelling,n) in enumerate(ranked[:3],1):
                if rank==1 or n>=.1:
                    rule=dict(unit=unit,spelling=spelling,rank=rank,expected_count=n);top3.append(rule)
                    if rank==1:top1.append(rule)
    return proposals,[dict(fold=fold,variant=variant,inventory='TOP1',rules=top1),dict(fold=fold,variant=variant,inventory='TOP3',rules=top3)]
def summarize(assessment,rule_assessment,proposals):
    groups={}
    for variant in ['OLD100','EXPANDED1000']:
        chosen=[r for r in assessment if r['variant']==variant];groups[variant]=dict(entries=len(chosen),proposed=sum(r['status']=='PROPOSED' for r in chosen),abstained=sum(r['status']=='ABSTAIN' for r in chosen),TOP1_matches=sum(r['proposal_in_annotation_inventory'] is True for r in chosen),inventories={inventory:dict(rules=sum(r['rule_count'] for r in rule_assessment if r['variant']==variant and r['inventory']==inventory),matching_rules=sum(r['matching_rules'] for r in rule_assessment if r['variant']==variant and r['inventory']==inventory)) for inventory in ['TOP1','TOP3']})
    old,new=groups['OLD100'],groups['EXPANDED1000'];multi=new['inventories']['TOP3'];pred=dict(complete_qualified_extraction_and_conservation_pending_audit=True,expanded_TOP1_match_gain_ge10=new['TOP1_matches']>=old['TOP1_matches']+10,expanded_proposal_gain_ge15=new['proposed']>=old['proposed']+15,expanded_TOP3_matching_gain_ge10_precision_ge_half=multi['matching_rules']>=new['TOP1_matches']+10 and 2*multi['matching_rules']>=multi['rules'])
    return dict(groups=groups,predictions=pred,joint_descriptive_pass=all(pred.values()),proposal_top_count_margins_below_1e_minus8={variant:sum(r['variant']==variant and r['status']=='PROPOSED' and r['top_count_margin'] is not None and r['top_count_margin']<1e-8 for r in proposals) for variant in groups})

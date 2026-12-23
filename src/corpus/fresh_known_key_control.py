def select_fresh(rows,inverse):
    oldgroups={r['group_id'] for r in rows if r['case']==0}
    if len(oldgroups)!=1:raise ValueError('Old source-group identity must be unique')
    for r in sorted(rows,key=lambda r:(r['case'],r['block_ordinal'])):
        if r['case']==0 or r['group_id'] in oldgroups or r['disposition']!='READY' or r['identity'] or int(r['actual']['count'])==0:continue
        key=r['case'],r['block_ordinal'];q=inverse[key]
        if q['status']=='EXACT' and 40<=len(r['target'])<=120 and 12<=len(set(r['target']))<=22:return r,q,sorted(oldgroups)
    return None,None,sorted(oldgroups)

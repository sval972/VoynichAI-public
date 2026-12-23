from collections import Counter
ILLUSTRATION={'La','Lc','Lf','Ln','Lp','Ls','Lt','Lz'}
ROLES=('ILLUSTRATION','PROSE','NEUTRAL_SHORT','EXTRANEOUS')

def role(kind):
    if kind in ILLUSTRATION:return 'ILLUSTRATION'
    if kind=='L0':return 'NEUTRAL_SHORT'
    if kind=='Lx':return 'EXTRANEOUS'
    if kind in ('P0','P1'):return 'PROSE'
    if kind.startswith('L'):raise ValueError('Undocumented L type')
    return 'OTHER'

def qualified(r):
    if r['split']!='train':raise ValueError('Protected input')
    return bool(r['strict_tokens']) and not r['flags'] and not r['invalid_locus'] and all(b=='certain' for b in r['boundaries'])

def entries(rows,source):
    out=[]
    for r in rows:
        if not qualified(r):continue
        typ=role(r['locus_type'])
        if typ=='OTHER':continue
        for i,t in enumerate(r['strict_tokens']):out.append(dict(source_id=source,token=t,locus_id=r['locus_id'],token_index=i,role=typ,locus_type=r['locus_type'],locator=r['locator'],page=r['page'],physical_group=r['folio_group'],complete_single_illustration=typ=='ILLUSTRATION' and len(r['strict_tokens'])==1))
    return out

def graph(es):
    by={}
    for e in es:by.setdefault(e['token'],[]).append(e)
    out=[]
    for t,items in sorted(by.items()):
        support={r:dict(occurrences=sum(e['role']==r for e in items),groups=sorted({e['physical_group'] for e in items if e['role']==r}),original_types=dict(sorted(Counter(e['locus_type'] for e in items if e['role']==r).items()))) for r in ROLES}
        ig=support['ILLUSTRATION']['groups'];pg=support['PROSE']['groups'];joint=sorted(set(ig+pg));single=sum(e['complete_single_illustration'] for e in items)
        out.append(dict(token=t,role_support=support,illustration_prose_groups=joint,cross_illustration_prose=bool(ig and pg),candidate=len(ig)>=2 and len(pg)>=2 and len(joint)>=3,complete_single_illustration_occurrences=single,incidence=items))
    return out

def rank(nodes):return sorted([n for n in nodes if n['candidate']],key=lambda n:(-min(len(n['role_support']['ILLUSTRATION']['groups']),len(n['role_support']['PROSE']['groups'])),-len(n['illustration_prose_groups']),len(n['token']),n['token']))

def cohort_summary(rows,nodes):
    qs=[r for r in rows if qualified(r)]
    ranked=rank(nodes);single=[n for n in ranked if n['complete_single_illustration_occurrences']>0]
    return dict(rows=len(rows),qualified_rows=len(qs),qualified_original_types=dict(sorted(Counter(r['locus_type'] for r in qs).items())),qualified_role_loci={r:sum(role(x['locus_type'])==r for x in qs) for r in ROLES+('OTHER',)},role_occurrences={r:sum(n['role_support'][r]['occurrences'] for n in nodes) for r in ROLES},all_surface_types=len(nodes),cross_illustration_prose_types=sum(n['cross_illustration_prose'] for n in nodes),candidate_types=len(ranked),candidate_complete_single_illustration_types=len(single),candidate_single_spanning_multiple_illustration_types=sum(len(n['role_support']['ILLUSTRATION']['original_types'])>=2 for n in single))

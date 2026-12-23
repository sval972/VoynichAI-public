"""Conservative source-surface incidence graph; roles are format metadata."""
from collections import Counter

LABEL_TYPES={'L0','L1','Lz'}
PROSE_TYPES={'P0','P1'}

def assess(r):
    if r['split']!='train':raise ValueError('Protected input')
    reasons=list(r['flags'])
    if not r['strict_tokens']:reasons.append('no_plain_strict_tokens')
    if r['invalid_locus']:reasons.append('invalid_locus')
    if any(b!='certain' for b in r['boundaries']):reasons.append('uncertain_boundary')
    role='LABEL' if r['locus_type'] in LABEL_TYPES else 'PROSE' if r['locus_type'] in PROSE_TYPES else 'OTHER'
    return dict(role=role,qualified=not reasons,reasons=sorted(set(reasons)))

def pairing(rows):
    by={}
    for r in rows:
        a=assess(r);d=by.setdefault(r['locus_id'],{})
        if r['source_id'] in d:raise ValueError('Duplicate source locus')
        d[r['source_id']]=(r,a)
    out=[]
    for locus,d in sorted(by.items()):
        a=d.get('ZL');b=d.get('IT');ok=bool(a and b and a[1]['qualified'] and b[1]['qualified'] and a[0]['text_without_comments']==b[0]['text_without_comments'] and a[0]['locus_type']==b[0]['locus_type'])
        reasons=[]
        if not (a and b):reasons.append('missing_witness')
        else:
            if not (a[1]['qualified'] and b[1]['qualified']):reasons.append('unqualified_witness')
            if a[0]['text_without_comments']!=b[0]['text_without_comments']:reasons.append('whole_locus_literal_disagreement')
            if a[0]['locus_type']!=b[0]['locus_type']:reasons.append('locus_type_disagreement')
            if a[0]['folio_group']!=b[0]['folio_group']:raise ValueError('Physical group disagreement')
        out.append(dict(locus_id=locus,corroborated=ok,reasons=reasons,ZL=None if a is None else dict(row=a[0],assessment=a[1]),IT=None if b is None else dict(row=b[0],assessment=b[1])))
    return out

def occurrences(rows,source):
    out=[]
    for r in rows:
        a=assess(r)
        if not a['qualified'] or a['role']=='OTHER':continue
        for i,token in enumerate(r['strict_tokens']):
            out.append(dict(source_id=source,token=token,locus_id=r['locus_id'],token_index=i,role=a['role'],locus_type=r['locus_type'],locator=r['locator'],page=r['page'],physical_group=r['folio_group'],complete_single_label=a['role']=='LABEL' and len(r['strict_tokens'])==1))
    return out

def graph(entries):
    by={}
    for e in entries:by.setdefault(e['token'],[]).append(e)
    out=[]
    for token,es in sorted(by.items()):
        lab=[e for e in es if e['role']=='LABEL'];pro=[e for e in es if e['role']=='PROSE'];lg=sorted({e['physical_group'] for e in lab});pg=sorted({e['physical_group'] for e in pro});ug=sorted(set(lg+pg))
        single=sum(e['complete_single_label'] for e in lab);candidate=len(lg)>=2 and len(pg)>=2 and len(ug)>=3
        out.append(dict(token=token,label_occurrences=len(lab),prose_occurrences=len(pro),label_groups=lg,prose_groups=pg,total_groups=ug,complete_single_label_occurrences=single,cross_role=bool(lab and pro),candidate=candidate,incidence=es))
    return out

def rank(nodes):
    return sorted([n for n in nodes if n['candidate']],key=lambda n:(-min(len(n['label_groups']),len(n['prose_groups'])),-len(n['total_groups']),len(n['token']),n['token']))

def summary(rows,pairs,graphs):
    sources={}
    for s in ('ZL','IT'):
        rs=[r for r in rows if r['source_id']==s];qualified=[r for r in rs if assess(r)['qualified']]
        sources[s]=dict(source_rows=len(rs),all_locus_types=dict(sorted(Counter(r['locus_type'] for r in rs).items())),qualified_locus_types=dict(sorted(Counter(r['locus_type'] for r in qualified).items())),qualified_role_loci={role:sum(assess(r)['role']==role for r in qualified) for role in ('LABEL','PROSE','OTHER')})
    cohorts={}
    for s,ns in graphs.items():
        ranked=rank(ns);cohorts[s]=dict(all_types=len(ns),label_types=sum(n['label_occurrences']>0 for n in ns),prose_types=sum(n['prose_occurrences']>0 for n in ns),cross_role_types=sum(n['cross_role'] for n in ns),candidate_types=len(ranked),candidate_complete_single_label_types=sum(n['complete_single_label_occurrences']>0 for n in ranked),role_occurrences={role:sum(n[role.lower()+'_occurrences'] for n in ns) for role in ('LABEL','PROSE')})
    return dict(sources=sources,paired_loci=len(pairs),corroborated_loci=sum(p['corroborated'] for p in pairs),paired_failure_reasons=dict(sorted(Counter(reason for p in pairs for reason in p['reasons']).items())),cohorts=cohorts,no_semantic_or_phonetic_assignment=True,no_independent_transcription_claim=True)

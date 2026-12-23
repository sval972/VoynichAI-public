"""Literal TRAIN context bookkeeping; no semantic or physical glyph labels."""
from collections import Counter,defaultdict
from copy import deepcopy

POSITIONS=('first','interior','last','only')
META=('page','folio_group','locus_type','locator')
SOURCE=('view','locus_id','page','folio_group','split','tokens','units','spans',
        'paragraph_start','paragraph_end','locus_type','locator',
        'source_line_start','source_line_end','source_sha256')

def position(i,n):
    if type(n) is not int or type(i) is not int or n<1 or not 0<=i<n:
        raise ValueError('Nonempty locus and valid index required')
    return 'only' if n==1 else 'first' if i==0 else 'last' if i==n-1 else 'interior'

def selected_records(records,views,split):
    selected={v:{} for v in views}
    for r in records:
        if r.get('view') not in selected or r.get('split')!='train':
            continue
        if split[r['folio_group']]['split']!='train' or r['page'] not in split[r['folio_group']]['pages']:
            raise ValueError('TRAIN membership mismatch')
        if not r['tokens'] or any(not isinstance(w,str) or not w for w in r['tokens']):
            raise ValueError('Empty token/locus')
        if len(r['tokens'])!=len(r['units']) or len(r['tokens'])!=len(r['spans']):
            raise ValueError('Formal annotations misaligned')
        if any(k not in r for k in SOURCE) or r['locus_id'] in selected[r['view']]:
            raise ValueError('Missing source fields or duplicate locus')
        if any(type(r[k]) is not bool for k in ('paragraph_start','paragraph_end')):
            raise ValueError('Unknown paragraph flag representation')
        selected[r['view']][r['locus_id']]=r
    return selected

def occurrence(r,i):
    d={k:deepcopy(r[k]) for k in SOURCE}
    d.update(token_index=i,word=r['tokens'][i],position=position(i,len(r['tokens'])),
             token_units=deepcopy(r['units'][i]),token_spans=deepcopy(r['spans'][i]))
    return d

def summarize(selected):
    occurrences=[];summary={}
    for view,byid in selected.items():
        all_roles=Counter();all_pos=Counter();all_joint=Counter()
        short_roles=Counter();short_pos=Counter();short_joint=Counter()
        bytype=defaultdict(list);all_words=Counter()
        for lid,r in sorted(byid.items()):
            for i,w in enumerate(r['tokens']):
                pos=position(i,len(r['tokens']));role=r['locus_type']
                all_words[w]+=1;all_roles[role]+=1;all_pos[pos]+=1;all_joint[(role,pos)]+=1
                if len(w)==1:
                    row=occurrence(r,i);occurrences.append(row);bytype[w].append(row)
                    short_roles[role]+=1;short_pos[pos]+=1;short_joint[(role,pos)]+=1
        types=[]
        for word,rows in sorted(bytype.items()):
            types.append(dict(word=word,occurrences=len(rows),loci=sorted({r['locus_id'] for r in rows}),
                folio_groups=sorted({r['folio_group'] for r in rows}),
                locus_type_counts=dict(sorted(Counter(r['locus_type'] for r in rows).items())),
                position_counts=dict(sorted(Counter(r['position'] for r in rows).items())),
                paragraph_start_counts={'flagged_true':sum(r['paragraph_start'] for r in rows),
                    'unmarked_unknown':sum(not r['paragraph_start'] for r in rows)},
                paragraph_end_counts={'flagged_true':sum(r['paragraph_end'] for r in rows),
                    'unmarked_unknown':sum(not r['paragraph_end'] for r in rows)},
                P0_occurrence_pointers=[[r['locus_id'],r['token_index']] for r in rows if r['locus_type']=='P0']))
        summary[view]=dict(tokens=sum(all_words.values()),word_types=len(all_words),loci=len(byid),
            folio_groups=len({r['folio_group'] for r in byid.values()}),
            short_occurrences=sum(short_roles.values()),short_types=len(types),types=types,
            opportunities_by_role=[dict(locus_type=k,all_tokens=all_roles[k],short_tokens=short_roles[k]) for k in sorted(all_roles)],
            opportunities_by_position=[dict(position=k,all_tokens=all_pos[k],short_tokens=short_pos[k]) for k in POSITIONS],
            opportunities_by_role_position=[dict(locus_type=k[0],position=k[1],all_tokens=all_joint[k],
                short_tokens=short_joint[k]) for k in sorted(all_joint)],
            paragraph_false_means='unmarked_unknown_not_proven_nonboundary')
    return occurrences,summary

def pair_contexts(selected,views):
    if len(views)!=2 or views[0]==views[1]:
        raise ValueError('Exactly two distinct views required')
    a,b=(selected[v] for v in views);out=[]
    for lid in sorted(set(a)|set(b)):
        ar=a.get(lid);br=b.get(lid);ats=ar['tokens'] if ar else [];bts=br['tokens'] if br else []
        for i in range(max(len(ats),len(bts))):
            if not ((i<len(ats) and len(ats[i])==1) or (i<len(bts) and len(bts[i])==1)):
                continue
            reasons=[]
            for name,r,ts in [('left',ar,ats),('right',br,bts)]:
                if r is None:reasons.append(name+'_locus_missing')
                elif i>=len(ts):reasons.append(name+'_position_missing')
                elif len(ts[i])!=1:reasons.append(name+'_token_not_short')
            if ar is not None and br is not None:
                if ats!=bts:reasons.append('full_token_lists_differ')
                for k in META:
                    if ar[k]!=br[k]:reasons.append(k+'_differs')
            if i<len(ats) and i<len(bts) and ats[i]!=bts[i]:reasons.append('literal_at_position_differs')
            out.append(dict(locus_id=lid,token_index=i,views=list(views),
                left=occurrence(ar,i) if i<len(ats) else None,
                right=occurrence(br,i) if i<len(bts) else None,
                status='CORROBORATED_FULL_LOCUS' if not reasons else 'BLOCKED',
                reasons=reasons))
    return out


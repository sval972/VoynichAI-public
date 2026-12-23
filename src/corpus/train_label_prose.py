"""Metadata-first TRAIN selection and nominal role support, without recurrence scoring."""
from collections import Counter,defaultdict
import re
from src.corpus.ivtff import PAGE,folio_group,parse_ivtff

LABEL_TYPES=frozenset(['L0','La','Lc','Lf','Ln','Lp','Ls','Lt','Lx','Lz'])
LOCATORS=frozenset('@+*=&~/')
CLOCK=re.compile(r'!((?:0?[1-9])|1[0-2]):([0-5][0-9])\Z')

def train_blocks(text,split):
    physical=text.splitlines();header=physical[0]
    if not header.startswith('#=IVTFF '):raise ValueError('Source format')
    blocks={};active=None
    for n,line in enumerate(physical[1:],2):
        match=PAGE.match(line)
        if match:
            page=match[1];group=folio_group(page)
            if group not in split:raise ValueError('Unknown source physical group')
            active=page if split[group]['split']=='train' else None
            if active:
                if active in blocks:raise ValueError('Repeated TRAIN header')
                blocks[active]=([header,line],[1,n])
        elif active:
            blocks[active][0].append(line);blocks[active][1].append(n)
    return {p:('\n'.join(lines)+'\n',positions) for p,(lines,positions) in blocks.items()}

def selected_rows(text,source,source_hash,split):
    result=[]
    for page,(block,positions) in train_blocks(text,split).items():
        rows,_=parse_ivtff(block,source,source_hash)
        for row in rows:
            if row['page']!=page or row['split']!='train' or split[row['folio_group']]['split']!='train':raise ValueError('Protected/misowned parser row')
            row['source_line_start']=positions[row['source_line_start']-1];row['source_line_end']=positions[row['source_line_end']-1]
            result.append(row)
    return result

def readiness(row):
    if row['split']!='train':raise ValueError('Protected input')
    role=row['locus_type'];reasons=[]
    if role not in LABEL_TYPES|{'P0','P1'}:reasons.append('other_role')
    if row['alphabet'] not in ('Eva-','EvaT'):reasons.append('unsupported_alphabet')
    if row['invalid_locus'] or row['locator']=='!':reasons.append('invalid_locus')
    if row['locator'] not in LOCATORS:reasons.append('undocumented_locator')
    if row['flags']:reasons.append('parser_flags')
    if not row['strict_tokens']:reasons.append('no_strict_tokens')
    if any(b!='certain' for b in row['boundaries']):reasons.append('uncertain_boundary')
    allowed=lambda c:bool(CLOCK.fullmatch(c)) if role in LABEL_TYPES else c in ('%','$') or re.fullmatch(r'@[A-Z]=.',c) is not None
    if any(not allowed(c) for c in row['inline_annotations']):reasons.append('unapproved_comment')
    plain=not reasons
    return dict(plain=plain,single_token=plain and len(row['strict_tokens'])==1 and not row['boundaries'],reasons=reasons,
        linked_locator=row['locator'] in '=~&/',nominal_role_only=True)

def inventory(rows):
    indexed={};annotated=[];pages=defaultdict(lambda:defaultdict(Counter))
    for i,row in enumerate(rows):
        key=(row['source_id'],row['locus_id'])
        if row['source_id'] not in ('ZL','IT') or row['transcriber'] not in ('',None) or key in indexed:raise ValueError('Unexpected source, transcriber or duplicate locus')
        ready=readiness(row);indexed[key]=i;annotated.append(ready)
        counter=pages[row['page']][row['source_id']+'|'+row['locus_type']]
        counter['rows']+=1;counter['plain']+=int(ready['plain']);counter['plain_single']+=int(ready['single_token'])
    pairs=[]
    for locus in sorted({l for s,l in indexed}):
        indices={s:indexed.get((s,locus)) for s in ('ZL','IT')};available=[rows[i] for i in indices.values() if i is not None]
        if len({(r['page'],r['folio_group']) for r in available})!=1:raise ValueError('Misowned exact locus')
        same=len(available)==2 and available[0]['locus_type']==available[1]['locus_type']
        plain=all(annotated[i]['plain'] for i in indices.values() if i is not None) and len(available)==2
        exact=len(available)==2 and available[0]['text_without_comments']==available[1]['text_without_comments']
        paired=same and plain and exact
        pairs.append(dict(locus_id=locus,page=available[0]['page'],folio_group=available[0]['folio_group'],source_indices=indices,
            witness_roles={s:rows[i]['locus_type'] if i is not None else None for s,i in indices.items()},both_present=len(available)==2,
            same_role=same,role=available[0]['locus_type'] if same else None,both_plain=plain,exact_full_literal_equal=exact,
            paired_plain_equal=paired,paired_single=paired and all(annotated[i]['single_token'] for i in indices.values())))
    prose_pages={r['page'] for r in pairs if r['paired_plain_equal'] and r['role'] in ('P0','P1')}
    candidates=[r for r in pairs if r['paired_single'] and r['role'] in ('Lf','Lp') and r['page'] in prose_pages]
    per_source={s:dict(rows=sum(r['source_id']==s for r in rows),
        label_rows=sum(r['source_id']==s and r['locus_type'] in LABEL_TYPES for r in rows),
        prose_rows=sum(r['source_id']==s and r['locus_type'] in ('P0','P1') for r in rows),
        plain_labels=sum(r['source_id']==s and r['locus_type'] in LABEL_TYPES and ready['plain'] for r,ready in zip(rows,annotated)),
        plain_prose=sum(r['source_id']==s and r['locus_type'] in ('P0','P1') and ready['plain'] for r,ready in zip(rows,annotated))) for s in ('ZL','IT')}
    roles={role:dict(shared=sum(r['same_role'] and r['role']==role for r in pairs),paired_plain_equal=sum(r['paired_plain_equal'] and r['role']==role for r in pairs),paired_single=sum(r['paired_single'] and r['role']==role for r in pairs)) for role in sorted(LABEL_TYPES|{'P0','P1'})}
    return dict(readiness=annotated,pairs=pairs,candidates=candidates,
        page_role_counts={page:{key:dict(value) for key,value in sorted(counters.items())} for page,counters in sorted(pages.items())},
        summary=dict(per_source=per_source,unique_loci=len(pairs),shared_loci=sum(r['both_present'] for r in pairs),
            missing_witness_loci=sum(not r['both_present'] for r in pairs),role_mismatches=sum(r['both_present'] and not r['same_role'] for r in pairs),
            roles=roles,paired_prose_pages=sorted(prose_pages),candidate_labels=len(candidates),candidate_pages=sorted({r['page'] for r in candidates}),candidate_physical_groups=sorted({r['folio_group'] for r in candidates}),
            recurrence_measured=False,meaning_or_physical_role_verified=False,independent_witness_truth=False))

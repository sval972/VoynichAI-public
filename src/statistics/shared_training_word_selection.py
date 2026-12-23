"""Outcome-independent type selection; witnesses remain separate."""
from collections import Counter,defaultdict
VIEWS=('ZL|strict-v1','IT|strict-v1')
def select_types(records,split,excluded=(),limit=6,min_count=5,min_groups=2):
    if any(type(n) is not int or n<1 for n in [limit,min_count,min_groups]):raise ValueError('Positive selection bounds required')
    if not isinstance(records,list) or not isinstance(split,dict):raise ValueError('Explicit rows and split required')
    by_view={v:{} for v in VIEWS}
    for r in records:
        if r['view'] not in by_view or r['locus_type'] not in ['P0','P1']:continue
        group=r['folio_group']
        if r['split']!='train' or split.get(group,{}).get('split')!='train' or r['page'] not in split[group]['pages']:raise ValueError('Protected or inconsistent selected row')
        if r['locus_id'] in by_view[r['view']]:raise ValueError('Duplicate witness/locus')
        if not isinstance(r['tokens'],list) or any(type(w) is not str or not w for w in r['tokens']):raise ValueError('Literal nonempty tokens required')
        by_view[r['view']][r['locus_id']]=r
    common=sorted(set(by_view[VIEWS[0]])&set(by_view[VIEWS[1]]));counts={v:Counter() for v in VIEWS};groups={v:defaultdict(set) for v in VIEWS};references=[];members={v:[] for v in VIEWS}
    for locus in common:
        if by_view[VIEWS[0]][locus]['folio_group']!=by_view[VIEWS[1]][locus]['folio_group'] or by_view[VIEWS[0]][locus]['page']!=by_view[VIEWS[1]][locus]['page']:raise ValueError('Inconsistent physical locus metadata')
        for v in VIEWS:
            r=by_view[v][locus];members[v].append(dict(locus_id=locus,page=r['page'],folio_group=r['folio_group']))
            for i,word in enumerate(r['tokens']):counts[v][word]+=1;groups[v][word].add(r['folio_group']);references.append(dict(view=v,word=word,locus_id=locus,token_index=i,page=r['page'],folio_group=r['folio_group'],split='train'))
    ledger=[]
    for word in sorted(set(counts[VIEWS[0]])|set(counts[VIEWS[1]])):
        reasons=[]
        if word in excluded:reasons.append('ORIGINAL_QUERY')
        if not 3<=len(word)<=12 or not word.isascii() or not word.isalpha() or not word.islower():reasons.append('LITERAL_LENGTH_OR_ALPHABET')
        if any(counts[v][word]<min_count for v in VIEWS):reasons.append('WITNESS_FREQUENCY')
        if any(len(groups[v][word])<min_groups for v in VIEWS):reasons.append('PHYSICAL_GROUP_SUPPORT')
        ledger.append(dict(word=word,counts={v:counts[v][word] for v in VIEWS},physical_groups={v:sorted(groups[v][word]) for v in VIEWS},minimum_witness_count=min(counts[v][word] for v in VIEWS),eligible=not reasons,reasons=reasons))
    ranked=sorted((r for r in ledger if r['eligible']),key=lambda r:(-r['minimum_witness_count'],r['word']));selected=[r['word'] for r in ranked[:limit]]
    return dict(selected_words=selected,ranking=[r['word'] for r in ranked],selection_ledger=ledger,membership=members,selected_token_references=[r for r in references if r['word'] in selected],cohort_loci=len(common),witnesses_not_merged=True,no_matched_physical_word_alignment_claim=True)

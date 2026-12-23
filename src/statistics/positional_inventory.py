"""E030 descriptive positional inventory; no symbol merging or language model."""
from collections import Counter,defaultdict
WORD_ROLES=('initial','interior','final','singleton')
LINE_ROLES=('first','interior','last','only')
PARAGRAPH_ROLES=('marked_end','unmarked_unknown')
EVA_INVENTORY=tuple('abcdefghijklmnopqrstuvxyz')
def ratio(n,d):return n/d if d else None

def positions(n):
    if n<1:raise ValueError('Empty sequence')
    return ['singleton'] if n==1 else ['initial']+['interior']*(n-2)+['final']

def line_roles(n):
    if n<1:raise ValueError('Empty locus')
    return ['only'] if n==1 else ['first']+['interior']*(n-2)+['last']

def classify(n,types,folios,final,background):
    if not 0<=final<=n:raise ValueError('Invalid counts')
    if n<50 or types<10 or folios<5:return 'insufficient_support'
    if final==n:return 'no_observed_nonfinal'
    if final/n>=.95:return 'strong_final_preference'
    return 'end_enriched' if final/n>background else 'not_end_enriched'

def occurrences(records,representation):
    if representation not in ('EVA','STA'):raise ValueError('Unsupported units')
    seen=set()
    for r in records:
        if r['split']!='train':raise ValueError('Nontraining data')
        if r['locus_id'] in seen:raise ValueError('Duplicate locus')
        seen.add(r['locus_id'])
        if not isinstance(r['paragraph_end'],bool):raise ValueError('Paragraph flag must be explicit boolean')
        if not r['tokens'] or any(not t for t in r['tokens']):raise ValueError('Empty token/locus')
        units=[list(t) for t in r['tokens']] if representation=='EVA' else r['units']
        if len(units)!=len(r['tokens']) or any(not x for x in units):raise ValueError('Misaligned units')
        pr='marked_end' if r['paragraph_end'] else 'unmarked_unknown'
        for ti,(word,seq,lr) in enumerate(zip(r['tokens'],units,line_roles(len(units)))):
            for ui,(unit,wr) in enumerate(zip(seq,positions(len(seq)))):
                yield unit,wr,lr,pr,word,r['folio_group'],r['locus_id'],ti,ui

def inventory(records,representation,alphabet):
    alphabet=tuple(sorted(alphabet))
    if len(set(alphabet))!=len(alphabet):raise ValueError('Duplicate alphabet')
    cells=defaultdict(lambda:[0,set(),set()])
    uc=Counter();fc=Counter();lc=Counter();ut=defaultdict(set);ft=defaultdict(set);nt=defaultdict(set)
    uf=defaultdict(Counter);ff=defaultdict(set);nf=defaultdict(set)
    line_counts=Counter();line_final=Counter();line_totals=Counter();token_lines=Counter()
    for r in records:token_lines.update(line_roles(len(r['tokens'])))
    for unit,wr,lr,pr,word,folio,*_ in occurrences(records,representation):
        if unit not in alphabet:raise ValueError('Unit outside frozen inventory: '+unit)
        c=cells[unit,wr,lr,pr];c[0]+=1;c[1].add(word);c[2].add(folio)
        uc[unit]+=1;ut[unit].add(word);uf[unit][folio]+=1;line_counts[unit,lr]+=1;line_totals[lr]+=1
        if wr in ('final','singleton'):
            fc[unit]+=1;ft[unit].add(word);ff[unit].add(folio);line_final[unit,lr]+=1
            if lr in ('last','only'):lc[unit]+=1
        else:nt[unit].add(word);nf[unit].add(folio)
    tokens=sum(token_lines.values());units=sum(uc.values());loci=len(records)
    assert sum(fc.values())==tokens
    background=ratio(tokens,units);line_background=ratio(loci,tokens)
    rows=[];cell_rows=[];folio_rows=[]
    for unit in alphabet:
        n=uc[unit];f=fc[unit];end=ratio(f,n);line_end=ratio(lc[unit],f)
        rows.append(dict(unit=unit,occurrences=n,final=f,nonfinal=n-f,types=len(ut[unit]),final_types=len(ft[unit]),nonfinal_types=len(nt[unit]),folios=len(uf[unit]),final_folios=len(ff[unit]),nonfinal_folios=len(nf[unit]),max_folio_fraction=ratio(max(uf[unit].values(),default=0),n),p_final_given_unit=end,p_unit_given_final=ratio(f,tokens),final_enrichment=ratio(end,background) if end is not None else None,line_final_final_count=lc[unit],p_line_final_given_final=line_end,line_final_enrichment=ratio(line_end,line_background) if line_end is not None else None,classification=classify(n,len(ut[unit]),len(uf[unit]),f,background),line_roles={lr:dict(occurrences=line_counts[unit,lr],final=line_final[unit,lr],p_final_given_unit=ratio(line_final[unit,lr],line_counts[unit,lr]),p_unit_given_final=ratio(line_final[unit,lr],token_lines[lr])) for lr in LINE_ROLES}))
        for wr in WORD_ROLES:
            for lr in LINE_ROLES:
                for pr in PARAGRAPH_ROLES:
                    count,types,folios=cells[unit,wr,lr,pr]
                    cell_rows.append(dict(unit=unit,word_role=wr,line_role=lr,paragraph_role=pr,occurrences=count,types=len(types),folios=len(folios)))
        folio_rows.extend(dict(unit=unit,folio_group=g,occurrences=n) for g,n in sorted(uf[unit].items()))
    pair=[]
    if representation=='EVA':
        for lr in LINE_ROLES:
            for pr in PARAGRAPH_ROLES:
                values={u:sum(cells[u,wr,lr,pr][0] for wr in ('final','singleton')) for u in ('r','m')}
                pair.append(dict(line_role=lr,paragraph_role=pr,r_final=values['r'],m_final=values['m'],m_fraction=ratio(values['m'],sum(values.values()))))
    return dict(loci=loci,folios=len({r['folio_group'] for r in records}),tokens=tokens,unit_occurrences=units,background_final_fraction=background,background_line_final_token_fraction=line_background,line_token_opportunities=dict(token_lines),line_unit_opportunities=dict(line_totals),units=rows,rm_final_pair=pair),cell_rows,folio_rows

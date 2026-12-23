def capacity(strings,limit):
    if type(limit) is not int or limit<1 or type(strings) not in (list,tuple) or any(type(v) is not str for v in strings):raise ValueError('Exact string list and positive integer capacity required')
    distinct=sorted(set(strings));status='UNKNOWN_NO_QUALIFIED_LABELS' if not strings else ('REFUTED_FIXED_LITERAL_CAPACITY' if len(distinct)>limit else 'NOT_REFUTED_NOT_CONFIRMED')
    return dict(limit=limit,observed_labels=len(strings),distinct_lower_bound=len(distinct),distinct_literal_strings=distinct,status=status)
def evaluate(rows):
    if type(rows) is not list:raise ValueError('Full source ledger required')
    qualified=[];seen=set()
    for index,r in enumerate(rows):
        if r['locus_id'] in seen:raise ValueError('Duplicate source locus')
        seen.add(r['locus_id'])
        if type(r['plain_equal']) is not bool:raise ValueError('Explicit qualification flag required')
        if r['plain_equal']:
            if not(r['both_plain'] and r['literal_equal'] and type(r['ZL_literal']) is str and r['ZL_literal']==r['IT_literal']):raise ValueError('Qualification/source equality mismatch')
            qualified.append(dict(source_index=index,locus_id=r['locus_id'],page=r['page'],physical_group=r['physical_group'],literal_label=r['ZL_literal']))
    pages=sorted(set(r['page'] for r in rows));perpage={p:capacity([r['literal_label'] for r in qualified if r['page']==p],1) for p in pages};strings=[r['literal_label'] for r in qualified];pooled={str(n):capacity(strings,n) for n in [12,13,30,31]}
    return dict(full_source_loci=len(rows),qualified_loci=len(qualified),rejected_source_indices=[i for i,r in enumerate(rows) if not r['plain_equal']],qualified_ledger=qualified,panel_constant=perpage,pooled_capacity=pooled,observed_type_counts_are_lower_bounds=True,not_semantic_names_or_physical_glyph_truth=True)

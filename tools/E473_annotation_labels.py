from decimal import Decimal

def literal(value):
    if value is None:
        return dict(state='missing',literal=None)
    if type(value) is not str:
        return dict(state='non_string',literal=None,source_type=type(value).__name__)
    return dict(state='empty' if value=='' else 'available',literal=value)

def numeric(value):
    if type(value) not in (int,Decimal):
        raise ValueError('Exact source number required')
    return str(value)

def inventory(raw):
    vectors=[]
    for ordinal,v in enumerate(raw['tokenVecs']):
        if type(v['tokenIdx']) is not int or ('gallowId' in v and type(v['gallowId']) is not int):
            raise ValueError('Integer source keys required')
        vectors.append(dict(source_ordinal=ordinal,tokenIdx=v['tokenIdx'],
                            gallowId=v.get('gallowId'),token=literal(v.get('token')),
                            source=literal(v.get('source')),
                            a=[numeric(x) for x in v['a']],e=[numeric(x) for x in v['e']]))
    links=[]
    for ordinal,g in enumerate(raw['gallows']):
        matches=[v for v in vectors if v['gallowId']==g['id'] and v['tokenIdx']==g['tokenIdx']]
        gt=literal(g.get('token'))
        agreement=(len(matches)==1 and gt['state']=='available' and
                   matches[0]['token']['state']=='available' and
                   gt['literal']==matches[0]['token']['literal'])
        links.append(dict(gallow_source_ordinal=ordinal,id=g['id'],tokenIdx=g['tokenIdx'],
                          gallow_token=gt,matching_vector_ordinals=[v['source_ordinal'] for v in matches],
                          exact_nonempty_agreement=agreement,
                          wordVec=[numeric(x) for x in g['wordVec']]))
    return dict(vectors=vectors,links=links,
                exact_nonempty_agreements=sum(v['exact_nonempty_agreement'] for v in links),
                available_vector_tokens=sum(v['token']['state']=='available' for v in vectors),
                weak_source_labels_only=True)

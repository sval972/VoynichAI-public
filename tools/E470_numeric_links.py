from fractions import Fraction as F
from decimal import Decimal
import math
def numeric(v):
    if type(v) not in (int,Decimal) or (type(v) is Decimal and not v.is_finite()):raise ValueError('Finite source decimal numeric field required')
    return F(v)
def endpoints(row):
    if type(row.get('a')) is not list or type(row.get('e')) is not list or len(row['a'])!=2 or len(row['e'])!=2:raise ValueError('Two endpoint pairs required')
    return list(map(numeric,row['a']+row['e']))
def links(gallows,vectors):
    rows=[]
    for index,g in enumerate(gallows):
        if type(g['id']) is not int or type(g['tokenIdx']) is not int or type(g['wordVec']) is not list or len(g['wordVec'])!=4:raise ValueError('Valid numeric gallow fields required')
        word=list(map(numeric,g['wordVec']));possible=[i for i,v in enumerate(vectors) if type(v.get('tokenIdx')) is int and v['tokenIdx']==g['tokenIdx']];matched=[i for i in possible if type(vectors[i].get('gallowId')) is int and vectors[i]['gallowId']==g['id']];exact=False;point=None
        if len(matched)==1:point=endpoints(vectors[matched[0]]);exact=point==word
        nonzero=point is not None and (point[0]!=point[2] or point[1]!=point[3]);supported=len(matched)==1 and exact and nonzero;angle=math.degrees(math.atan2(float(point[3]-point[1]),float(point[2]-point[0]))) if supported else None
        rows.append(dict(id=g['id'],gallow_source_index=index,token_index=g['tokenIdx'],token_index_candidate_source_indices=possible,joint_id_candidate_source_indices=matched,word_vector_fraction=list(map(str,word)),matched_endpoints_fraction=None if point is None else list(map(str,point)),exact_endpoint_equality=exact,nonzero_vector=nonzero,status='SUPPORTED_SOURCE_NUMERIC_LINK' if supported else 'UNKNOWN_OR_REFUSED_LINK',direction_degrees=angle))
    return rows

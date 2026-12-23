"""Exact E034 TRAIN provenance gate and supplied-point evaluation only."""
from fractions import Fraction
from src.corpus.spatial_components import box_iou,translate_box

def admit_metadata(split,mapping,regions):
    group=split.get('f85_f86')
    if not isinstance(group,dict) or group.get('split')!='train' or 'f86v5' not in group.get('pages',[]):
        raise ValueError('Current exact group/page is not TRAIN')
    matches=[m for m in mapping['mappings'] if m['slot']=='P2']
    if len(matches)!=1:raise ValueError('Ambiguous case')
    case=matches[0]
    if case['page']!='f86v5' or case['locus_id']!='f86v5.27':raise ValueError('Wrong fixed case')
    documented=case['documented_surfaces'].get('f86v5')
    if not documented or documented['split']!='train' or documented['folio_group']!='f85_f86':raise ValueError('Old/current ownership disagree')
    selected={}
    expected={'P2_context':('data/images/E034/P2_context.png',[330,2020,2180,2250]),
              'P2_detail':('data/images/E034/P2_detail.png',[1810,2075,2085,2195])}
    for name,(path,box) in expected.items():
        found=[r for r in regions if r['name']==name]
        if len(found)!=1 or found[0]['slot']!='P2' or found[0]['path']!=path or found[0]['box']!=box:raise ValueError('Wrong fixed region')
        selected[name]=found[0]
    c=selected['P2_context']['box'];d=selected['P2_detail']['box']
    if not (c[0]<=d[0]<d[2]<=c[2] and c[1]<=d[1]<d[3]<=c[3]):raise ValueError('Detail outside context')
    return selected

def evaluate_point(measured,annotation):
    failures=[];overlap=Fraction(0,1);body=None;matching=[];relative=None
    origin=annotation['source_origin']
    reference=translate_box(annotation['reference_hint_detail'],origin)
    point=translate_box(annotation['point_hint_detail'],origin)
    if measured['body_id'] is None:failures.append('NO_REFERENCE')
    else:
        body=measured['components'][measured['body_id']]
        overlap=box_iou(translate_box(body['bbox'],origin),reference)
        if overlap<Fraction(1,2):failures.append('REFERENCE_HINT_IOU')
    if measured['body_height']<20:failures.append('REFERENCE_HEIGHT')
    for i in measured['candidate_ids']:
        b=translate_box(measured['components'][i]['bbox'],origin)
        if point[0]<=b[0] and point[1]<=b[1] and b[2]<=point[2] and b[3]<=point[3]:matching.append(i)
    if len(matching)!=1:failures.append('POINT_MATCH_COUNT')
    if body is not None and len(matching)==1:
        dot=measured['components'][matching[0]];x0,y0,x1,y1=body['bbox']
        relative=[(dot['centroid'][0]-x0)/(x1-x0),(dot['centroid'][1]-y0)/(y1-y0)]
        if relative[0]<=1:failures.append('POINT_NOT_RIGHT_OF_REFERENCE')
    return dict(pass_all=not failures,failures=failures,matching_candidate_ids=matching,
                all_candidate_ids=measured['candidate_ids'],extra_candidate_ids=[i for i in measured['candidate_ids'] if i not in matching],
                reference_hint_iou=dict(numerator=overlap.numerator,denominator=overlap.denominator),
                point_relative_xy=relative,point_function='UNKNOWN')

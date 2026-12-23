"""Complete one-observer record schema/gate A; candidate units, no correspondence."""
import json
CONF=['HIGH','MEDIUM','LOW','UNKNOWN']
FLAGS=['independent_paleographic_verification','word_correspondence_established','complete_encoder_established','native_Voynich_inference']
def inspect(raw,s):
    assert type(raw)is bytes and len(raw)<=s['body_cap']
    def unique(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def badconstant(v):raise ValueError('Nonfinite')
    d=json.loads(raw.decode('utf8'),object_pairs_hook=unique,parse_constant=badconstant)
    assert type(d)is dict and set(d)==set(FLAGS+['observer_count','leaves','observations','inferences','unknowns','contradictions'])
    assert type(d['observer_count'])is int and d['observer_count']==1
    for f in FLAGS:assert d[f]is False
    def text(v,cap,empty=False):
        assert type(v)is str and len(v)<=cap and (empty or len(v)>0)and all(not 0xD800<=ord(c)<=0xDFFF for c in v)
    for name in ['observations','inferences','unknowns','contradictions']:
        assert type(d[name])is list and len(d[name])<=8
        for value in d[name]:text(value,300)
    assert type(d['leaves'])is list and len(d['leaves'])==2
    usable=True;passes=[]
    for leaf,target in zip(d['leaves'],s['targets']):
        assert type(leaf)is dict and set(leaf)=={'role','whole_frame_visible','appearance','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous','row_box','selection_note','groups'}and leaf['role']==target['role']
        assert leaf['appearance']in ['HANDWRITTEN','PRINTED','MIXED','UNKNOWN']
        for key in ['whole_frame_visible','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous']:assert type(leaf[key])is bool
        width,height=target['dimensions']
        def box(v):
            if v is None:return
            assert type(v)is list and len(v)==4 and all(type(x)is int for x in v)
            assert 0<=v[0]<v[2]<=width and 0<=v[1]<v[3]<=height
        box(leaf['row_box']);text(leaf['selection_note'],1500)
        usable=usable and all(leaf[k]for k in ['whole_frame_visible','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous'])and leaf['row_box']is not None
        assert type(leaf['groups'])is list and len(leaf['groups'])==2
        for group,name in zip(leaf['groups'],['FIRST_GROUP','NEXT_GROUP']):
            extra={'literal','alternatives','reading_confidence'}if target['role']=='ENGLISH'else set()
            assert type(group)is dict and set(group)=={'name','box','localisation_confidence','visual_note'}|extra and group['name']==name
            box(group['box']);assert group['localisation_confidence']in CONF;text(group['visual_note'],1000)
            if group['box']is not None and leaf['row_box']is not None:
                x0,y0,x1,y1=group['box'];rx0,ry0,rx1,ry1=leaf['row_box'];assert rx0<=x0<x1<=rx1 and ry0<=y0<y1<=ry1
            if name=='NEXT_GROUP'and group['box']is not None and leaf['groups'][0]['box']is not None:assert leaf['groups'][0]['box'][0]<group['box'][0]
            ok=group['box']is not None and group['localisation_confidence']=='HIGH'
            if extra:
                literal=group['literal']
                if literal is not None:text(literal,128);assert any(not c.isspace()for c in literal)
                assert type(group['alternatives'])is list and len(group['alternatives'])<=4
                for alt in group['alternatives']:text(alt,128)
                assert len(set(group['alternatives']))==len(group['alternatives'])and group['reading_confidence']in CONF
                ok=ok and literal is not None and group['reading_confidence']=='HIGH'and not group['alternatives']
            passes.append(ok)
    primary=all(passes)if usable else None
    status='UNASSESSED_FRAME_OR_FIRST_GROUP_SELECTION'if primary is None else'FIXED_FIRST_GROUP_CANDIDATES_ONLY'if primary else'FIXED_FIRST_GROUP_CANDIDATES_NOT_READY'
    summary=dict(observation=d,fixed_group_candidate_passes=passes,mechanical_record_check='PASS',observer_count=1,independent_paleographic_verification=False,word_correspondence_established=False)
    assert len(json.dumps(summary,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))<=s['summary_payload_cap']
    return dict(status=status,primary=primary,summary=summary,complete_record=summary)

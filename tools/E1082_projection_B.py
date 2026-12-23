"""Independent explicit schema/gate B; no producer imports or pixel assertions."""
import json
from tools.E844_io import decode
def inspect(raw,s):
    if type(raw)!=bytes or len(raw)>s['body_cap']:raise ValueError('Record bound')
    doc=decode(raw)
    keys=['leaves','observer_count','independent_paleographic_verification','word_correspondence_established','complete_encoder_established','native_Voynich_inference','observations','inferences','unknowns','contradictions']
    if type(doc)!=dict or sorted(doc)!=sorted(keys):raise ValueError('Root keys')
    if type(doc['observer_count'])!=int or doc['observer_count']!=1:raise ValueError('Observer')
    for k in ['independent_paleographic_verification','word_correspondence_established','complete_encoder_established','native_Voynich_inference']:
        if doc[k]is not False:raise ValueError('Unsupported promotion')
    def string(value,limit):
        if type(value)!=str or not 1<=len(value)<=limit:raise ValueError('String')
    for k in ['observations','inferences','unknowns','contradictions']:
        if type(doc[k])!=list or len(doc[k])>8:raise ValueError('Notes')
        for item in doc[k]:string(item,300)
    leaves=doc['leaves']
    if type(leaves)!=list or len(leaves)!=2:raise ValueError('Leaves')
    complete=[];accepted=[]
    for i in range(2):
        leaf=leaves[i];target=s['targets'][i];want={'role','whole_frame_visible','appearance','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous','row_box','selection_note','groups'}
        if type(leaf)!=dict or set(leaf)!=want or leaf['role']!=target['role']:raise ValueError('Leaf schema/order')
        if leaf['appearance']not in ('HANDWRITTEN','PRINTED','MIXED','UNKNOWN'):raise ValueError('Appearance')
        flags=['whole_frame_visible','main_leaf_unambiguous','first_body_row_unambiguous','selection_unambiguous']
        if any(type(leaf[k])!=bool for k in flags):raise ValueError('Boolean')
        def rectangle(value):
            if value is None:return
            if type(value)!=list or len(value)!=4 or any(type(n)!=int for n in value):raise ValueError('Box')
            x0,y0,x1,y1=value;w,h=target['dimensions']
            if x0<0 or y0<0 or x1<=x0 or y1<=y0 or x1>w or y1>h:raise ValueError('Geometry')
        rectangle(leaf['row_box']);string(leaf['selection_note'],1500)
        complete.append(all(leaf[k]is True for k in flags)and leaf['row_box']is not None)
        groups=leaf['groups']
        if type(groups)!=list or len(groups)!=2:raise ValueError('Group count')
        for j in range(2):
            g=groups[j];want={'name','box','localisation_confidence','visual_note'}
            if i==0:want.update(['literal','alternatives','reading_confidence'])
            if type(g)!=dict or set(g)!=want or g['name']!=['FIRST_GROUP','NEXT_GROUP'][j]:raise ValueError('Group schema')
            rectangle(g['box']);string(g['visual_note'],1000)
            if g['localisation_confidence']not in ('HIGH','MEDIUM','LOW','UNKNOWN'):raise ValueError('Confidence')
            if g['box']is not None and leaf['row_box']is not None:
                b=g['box'];r=leaf['row_box']
                if b[0]<r[0]or b[1]<r[1]or b[2]>r[2]or b[3]>r[3]:raise ValueError('Group outside row')
            if j==1 and g['box']is not None and groups[0]['box']is not None and g['box'][0]<=groups[0]['box'][0]:raise ValueError('Left-to-right order')
            good=g['box']is not None and g['localisation_confidence']=='HIGH'
            if i==0:
                word=g['literal'];alts=g['alternatives']
                if word is not None:
                    string(word,128)
                    if word.isspace():raise ValueError('Empty reading')
                if type(alts)!=list or len(alts)>4:raise ValueError('Alternatives')
                for alternative in alts:string(alternative,128)
                if len(set(alts))!=len(alts)or g['reading_confidence']not in ('HIGH','MEDIUM','LOW','UNKNOWN'):raise ValueError('Reading confidence')
                good=good and word is not None and g['reading_confidence']=='HIGH'and len(alts)==0
            accepted.append(good)
    if complete!=[True,True]:answer=None;state='UNASSESSED_FRAME_OR_FIRST_GROUP_SELECTION'
    elif accepted==[True,True,True,True]:answer=True;state='FIXED_FIRST_GROUP_CANDIDATES_ONLY'
    else:answer=False;state='FIXED_FIRST_GROUP_CANDIDATES_NOT_READY'
    summary={'observation':doc,'fixed_group_candidate_passes':accepted,'mechanical_record_check':'PASS','observer_count':1,'independent_paleographic_verification':False,'word_correspondence_established':False}
    if len(json.dumps(summary,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))>s['summary_payload_cap']:raise ValueError('Whole summary bound')
    return {'status':state,'primary':answer,'summary':summary,'complete_record':summary}

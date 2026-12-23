"""Imperative whole one-observer two-render record; geometry is not glyph truth."""
import json
CONF=['HIGH','MEDIUM','LOW','UNKNOWN'];FLAGS=['independent_physical_verification','actual_pen_contact_ground_truth','complete_encoder_established','native_Voynich_inference']
def inspect(raw,s,targets):
    assert type(raw)is bytes and len(raw)<=s['observation_body_cap']
    def pairs(items):
        d={}
        for k,v in items:assert k not in d;d[k]=v
        return d
    def bad(v):raise ValueError('Nonfinite')
    d=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=bad);assert type(d)is dict and set(d)==set(FLAGS+['observer_count','corresponding_groups_visually_compatible','frames','observations','inferences','unknowns','contradictions'])and type(d['observer_count'])is int and d['observer_count']==1
    for k in FLAGS:assert d[k]is False
    assert d['corresponding_groups_visually_compatible']is True or d['corresponding_groups_visually_compatible']is False or d['corresponding_groups_visually_compatible']is None
    def text(v,n):assert type(v)is str and 0<len(v)<=n and all(not 0xd800<=ord(c)<=0xdfff for c in v)
    for k in ['observations','inferences','unknowns','contradictions']:
        assert type(d[k])is list and len(d[k])<=8
        for v in d[k]:text(v,300)
    assert type(targets)is list and len(targets)==2 and all(type(v)is dict and set(v)=={'role','dimensions'}and type(v['role'])is str and type(v['dimensions'])is list and len(v['dimensions'])==2 and all(type(x)is int and 0<x<=s['PNG_dimension_cap']for x in v['dimensions'])and v['dimensions'][0]*v['dimensions'][1]<=s['PNG_area_cap']for v in targets)
    assert type(d['frames'])is list and len(d['frames'])==2 and [v['role']for v in targets]==s['roles'];ready=d['corresponding_groups_visually_compatible']is True;passes=[]
    for frame,target in zip(d['frames'],targets):
        assert type(frame)is dict and set(frame)=={'role','whole_frame_visible','first_example_row_unambiguous','row_box','selection_note','pairs'}and frame['role']==target['role']and type(frame['whole_frame_visible'])is type(frame['first_example_row_unambiguous'])is bool;text(frame['selection_note'],1000);width,height=target['dimensions']
        def box(v):
            if v is None:return
            assert type(v)is list and len(v)==4 and all(type(x)is int for x in v)and 0<=v[0]<v[2]<=width and 0<=v[1]<v[3]<=height
        def inside(child,parent):return parent[0]<=child[0]<child[2]<=parent[2]and parent[1]<=child[1]<child[3]<=parent[3]
        box(frame['row_box']);assert type(frame['pairs'])is list and len(frame['pairs'])==6;frame_ready=frame['whole_frame_visible']and frame['first_example_row_unambiguous']and frame['row_box']is not None;previous=None
        for i,(v,label)in enumerate(zip(frame['pairs'],s['expected_labels'])):
            assert type(v)is dict and set(v)=={'order','expected_label','observed_literal','glyph_box','label_box','group_box','localisation_confidence','label_confidence','association_confidence','visual_note'}and type(v['order'])is int and v['order']==i+1 and v['expected_label']==label;text(v['visual_note'],500)
            for k in ['localisation_confidence','label_confidence','association_confidence']:assert v[k]in CONF
            for k in ['glyph_box','label_box','group_box']:box(v[k])
            if not frame['first_example_row_unambiguous']or frame['row_box']is None:assert v['glyph_box']is v['label_box']is v['group_box']is None
            if v['group_box']is not None:
                assert frame['row_box']is not None and inside(v['group_box'],frame['row_box'])
                if previous is not None:assert previous[2]<=v['group_box'][0]
                previous=v['group_box']
            for k in ['glyph_box','label_box']:
                if v[k]is not None:assert v['group_box']is not None and inside(v[k],v['group_box'])
            if v['observed_literal']is not None:text(v['observed_literal'],128)
            else:assert v['label_confidence']=='UNKNOWN'
            if v['glyph_box']is None or v['group_box']is None:assert v['localisation_confidence']=='UNKNOWN'
            if any(v[k]is None for k in ['glyph_box','label_box','group_box','observed_literal']):assert v['association_confidence']=='UNKNOWN'
            ok=all(v[k]is not None for k in ['glyph_box','label_box','group_box'])and v['observed_literal']==label and all(v[k]=='HIGH'for k in ['localisation_confidence','label_confidence','association_confidence']);passes.append(bool(frame_ready and ok));ready=ready and frame_ready and ok
    return dict(primary=True if ready else None,status='CANDIDATE_GRAPHIC_LABEL_ASSOCIATIONS'if ready else'UNASSESSED_FRAME_ROW_OR_GRAPHIC_LABEL_GROUPS',observation=d,all_twelve_candidate_passes=passes,independent_physical_verification=False,actual_pen_contact_ground_truth=False,complete_encoder_established=False,native_Voynich_inference=False)

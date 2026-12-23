"""Separate field-set/reduction implementation; same observer, no semantic corroboration."""
import json
def inspect(raw,s,targets):
    if type(raw)!=bytes or len(raw)>s['observation_body_cap']:raise ValueError('Record size')
    def unique(items):
        if len(set(k for k,v in items))!=len(items):raise ValueError('Duplicate')
        return dict(items)
    def bad(v):raise ValueError('Constant')
    record=json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=bad)
    flags=('independent_physical_verification','actual_pen_contact_ground_truth','complete_encoder_established','native_Voynich_inference');names=set(flags)|{'observer_count','corresponding_groups_visually_compatible','frames','observations','inferences','unknowns','contradictions'}
    if type(record)!=dict or set(record)!=names or type(record['observer_count'])!=int or record['observer_count']!=1 or any(record[k]is not False for k in flags):raise ValueError('Root types/claims')
    comparison=record['corresponding_groups_visually_compatible']
    if comparison is not True and comparison is not False and comparison is not None:raise ValueError('Comparison')
    def bounded(value,limit):
        if type(value)!=str or not 0<len(value)<=limit or any(55296<=ord(c)<=57343 for c in value):raise ValueError('Text')
    for name in ['observations','inferences','unknowns','contradictions']:
        value=record[name]
        if type(value)!=list or len(value)>8:raise ValueError('Notes')
        for note in value:bounded(note,300)
    frames=record['frames'];results=[]
    if type(targets)!=list or len(targets)!=2:raise ValueError('Target list')
    for target in targets:
        if type(target)!=dict or set(target)!={'role','dimensions'}or type(target['role'])!=str or type(target['dimensions'])!=list or len(target['dimensions'])!=2 or any(type(x)!=int or not 0<x<=s['PNG_dimension_cap']for x in target['dimensions'])or target['dimensions'][0]*target['dimensions'][1]>s['PNG_area_cap']:raise ValueError('Target geometry')
    if type(frames)!=list or len(frames)!=2 or [t['role']for t in targets]!=s['roles']:raise ValueError('Frames')
    for position in range(2):
        frame=frames[position];target=targets[position]
        if type(frame)!=dict or set(frame)!={'role','whole_frame_visible','first_example_row_unambiguous','row_box','selection_note','pairs'}or frame['role']!=target['role']or type(frame['whole_frame_visible'])!=bool or type(frame['first_example_row_unambiguous'])!=bool:raise ValueError('Frame schema')
        bounded(frame['selection_note'],1000);width,height=target['dimensions']
        def rectangle(value):
            if value is None:return
            if type(value)!=list or len(value)!=4 or any(type(x)!=int for x in value):raise ValueError('Box type')
            x0,y0,x1,y1=value
            if not 0<=x0<x1<=width or not 0<=y0<y1<=height:raise ValueError('Box extent')
        def contains(outer,inner):return outer[0]<=inner[0]and inner[2]<=outer[2]and outer[1]<=inner[1]and inner[3]<=outer[3]
        rectangle(frame['row_box']);rows=frame['pairs'];usable=frame['whole_frame_visible']and frame['first_example_row_unambiguous']and frame['row_box']is not None;last=None
        if type(rows)!=list or len(rows)!=6:raise ValueError('Six fixed candidates')
        for index in range(6):
            row=rows[index];expected=s['expected_labels'][index]
            if type(row)!=dict or set(row)!={'order','expected_label','observed_literal','glyph_box','label_box','group_box','localisation_confidence','label_confidence','association_confidence','visual_note'}or type(row['order'])!=int or row['order']!=index+1 or row['expected_label']!=expected:raise ValueError('Candidate schema')
            bounded(row['visual_note'],500)
            levels=[row[k]for k in ['localisation_confidence','label_confidence','association_confidence']]
            if any(c not in ['HIGH','MEDIUM','LOW','UNKNOWN']for c in levels):raise ValueError('Confidence')
            for key in ['glyph_box','label_box','group_box']:rectangle(row[key])
            if not frame['first_example_row_unambiguous']or frame['row_box']is None:
                if any(row[k]is not None for k in ['glyph_box','label_box','group_box']):raise ValueError('Ambiguous row boxes')
            group=row['group_box']
            if group is not None:
                if frame['row_box']is None or not contains(frame['row_box'],group)or last is not None and last[2]>group[0]:raise ValueError('Group ownership/order')
                last=group
            for key in ['glyph_box','label_box']:
                if row[key]is not None and(group is None or not contains(group,row[key])):raise ValueError('Child ownership')
            literal=row['observed_literal']
            if literal is None:
                if row['label_confidence']!='UNKNOWN':raise ValueError('Unknown literal confidence')
            else:bounded(literal,128)
            if(row['glyph_box']is None or group is None)and row['localisation_confidence']!='UNKNOWN':raise ValueError('Unknown localisation')
            if any(row[k]is None for k in ['glyph_box','label_box','group_box','observed_literal'])and row['association_confidence']!='UNKNOWN':raise ValueError('Unknown association')
            results.append(bool(usable and all(row[k]is not None for k in ['glyph_box','label_box','group_box'])and literal==expected and levels==['HIGH','HIGH','HIGH']))
    ready=comparison is True and all(results)
    return dict(primary=True if ready else None,status='CANDIDATE_GRAPHIC_LABEL_ASSOCIATIONS'if ready else'UNASSESSED_FRAME_ROW_OR_GRAPHIC_LABEL_GROUPS',observation=record,all_twelve_candidate_passes=results,independent_physical_verification=False,actual_pen_contact_ground_truth=False,complete_encoder_established=False,native_Voynich_inference=False)

"""Observation record checker B: explicit field/type loops and finite gate; no A import."""
import json
def inspect(raw,s):
    if type(raw)!=bytes or len(raw)>s['body_cap']:raise ValueError('Bound')
    def pairs(items):
        if len(items)!=len({k for k,v in items}):raise ValueError('Duplicate')
        return dict(items)
    def refuse(value):raise ValueError('Constant')
    d=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=refuse)
    keys=['whole_frame_visible','appearance','main_column_count','paired_rows_visible','row_selection_unambiguous','selection_note','rows','observer_count','independent_paleographic_verification']
    if type(d)!=dict or sorted(d)!=sorted(keys):raise ValueError('Fields')
    def string(x,n,allowempty=True):
        if type(x)!=str or len(x)>n or(not allowempty and not x)or any(55296<=ord(c)<=57343 for c in x):raise ValueError('String')
    for k in ['whole_frame_visible','paired_rows_visible','row_selection_unambiguous']:
        if d[k]is not None and type(d[k])!=bool:raise ValueError('Bool/None')
    if d['appearance']not in ('HANDWRITTEN','PRINTED','UNCERTAIN'):raise ValueError('Appearance')
    count=d['main_column_count']
    if count is not None and(type(count)!=int or count<1 or count>8):raise ValueError('Column count')
    if type(d['observer_count'])!=int or d['observer_count']!=1 or d['independent_paleographic_verification']is not False:raise ValueError('Observer')
    string(d['selection_note'],512)
    if type(d['rows'])!=list or len(d['rows'])!=2:raise ValueError('Rows')
    good=[]
    for i in range(2):
        row=d['rows'][i]
        if type(row)!=dict or sorted(row)!=sorted(['name','word_literal','alternatives','word_confidence','sign_localisation_confidence','pairing_confidence','visual_note'])or row['name']!=s['fixed_row_names'][i]:raise ValueError('Row fields')
        if row['word_literal']is not None:string(row['word_literal'],128,False)
        alternatives=row['alternatives']
        if type(alternatives)!=list or len(alternatives)>4:raise ValueError('Alternatives')
        seen=[]
        for x in alternatives:
            string(x,128,False)
            if x in seen or x==row['word_literal']:raise ValueError('Duplicate alternative')
            seen.append(x)
        ok=row['word_literal']is not None
        for k in ['word_confidence','sign_localisation_confidence','pairing_confidence']:
            if row[k]not in ('UNKNOWN','LOW','MEDIUM','HIGH'):raise ValueError('Confidence')
            if row[k]!='HIGH':ok=False
        if row['word_confidence']=='HIGH'and row['word_literal']is None:raise ValueError('High/null')
        string(row['visual_note'],512);good.append(ok)
    if d['whole_frame_visible']is not True or d['row_selection_unambiguous']is not True or d['paired_rows_visible']is not True:primary=None;status='UNASSESSED_FRAME_OR_ROWS'
    elif good==[True,True]:primary=True;status='TWO_FIXED_ROW_CANDIDATES_READABLE'
    else:primary=False;status='FIXED_ROW_CANDIDATE_GATE_FAILED'
    return dict(status=status,primary=primary,summary=dict(observation=d,fixed_row_candidate_passes=good,mechanical_record_check='PASS',independent_paleographic_verification=False,observer_count=1),complete_record=d)

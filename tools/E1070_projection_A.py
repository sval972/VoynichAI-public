"""Observation record checker A; no image access or independent visual-reading claim."""
import json
def inspect(raw,s):
    assert type(raw)is bytes and len(raw)<=s['body_cap']
    def unique(pairs):
        d={}
        for k,v in pairs:assert k not in d;d[k]=v
        return d
    def no_constant(x):raise ValueError('Nonfinite')
    d=json.loads(raw.decode('utf8'),object_pairs_hook=unique,parse_constant=no_constant)
    assert type(d)is dict and set(d)=={'whole_frame_visible','appearance','main_column_count','paired_rows_visible','row_selection_unambiguous','selection_note','rows','observer_count','independent_paleographic_verification'}
    def text(v,cap,empty=True):assert type(v)is str and(empty or len(v)>0)and len(v)<=cap and all(not 0xD800<=ord(c)<=0xDFFF for c in v)
    for k in ['whole_frame_visible','paired_rows_visible','row_selection_unambiguous']:assert d[k]is None or type(d[k])is bool
    assert d['appearance']in ['HANDWRITTEN','PRINTED','UNCERTAIN']and(d['main_column_count']is None or type(d['main_column_count'])is int and 1<=d['main_column_count']<=8)
    assert type(d['observer_count'])is int and d['observer_count']==1 and d['independent_paleographic_verification']is False;text(d['selection_note'],512)
    assert type(d['rows'])is list and len(d['rows'])==2
    passes=[]
    for i,row in enumerate(d['rows']):
        assert type(row)is dict and set(row)=={'name','word_literal','alternatives','word_confidence','sign_localisation_confidence','pairing_confidence','visual_note'}and row['name']==s['fixed_row_names'][i]
        word=row['word_literal']
        if word is not None:text(word,128,False)
        assert type(row['alternatives'])is list and len(row['alternatives'])<=4 and len(set(row['alternatives']))==len(row['alternatives'])
        for alt in row['alternatives']:text(alt,128,False);assert alt!=word
        for k in ['word_confidence','sign_localisation_confidence','pairing_confidence']:assert row[k]in ['UNKNOWN','LOW','MEDIUM','HIGH']
        if row['word_confidence']=='HIGH':assert word is not None
        text(row['visual_note'],512);passes.append(word is not None and all(row[k]=='HIGH'for k in ['word_confidence','sign_localisation_confidence','pairing_confidence']))
    usable=d['whole_frame_visible']is True and d['row_selection_unambiguous']is True and d['paired_rows_visible']is True
    primary=all(passes)if usable else None
    status='UNASSESSED_FRAME_OR_ROWS'if primary is None else'TWO_FIXED_ROW_CANDIDATES_READABLE'if primary else'FIXED_ROW_CANDIDATE_GATE_FAILED'
    return dict(status=status,primary=primary,summary=dict(observation=d,fixed_row_candidate_passes=passes,mechanical_record_check='PASS',independent_paleographic_verification=False,observer_count=1),complete_record=d)

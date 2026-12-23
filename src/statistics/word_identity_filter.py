"""Restrict complete factors by word identity, retaining every raw/cut support."""

def restrict_word_identities(tables,anchors,word_count):
    if type(word_count) is not int or not 1<=word_count<=100000:
        raise ValueError('Bounded original vocabulary required')
    if not isinstance(tables,(list,tuple)) or len(tables)>128 or any(t.get('status')!='COMPLETE' for t in tables):
        raise ValueError('Only complete original factors')
    if not isinstance(anchors,(list,tuple)) or any(not isinstance(p,(list,tuple)) or len(p)!=2 or type(p[0]) is not int or type(p[1]) is not int or not 0<=p[0]<len(tables) or not 0<=p[1]<word_count for p in anchors):
        raise ValueError('Literal group/word indices required')
    hints=dict(anchors)
    if len(hints)!=len(anchors):raise ValueError('At most one identity per group')
    groups=[];indices=[]
    for gi,table in enumerate(tables):
        selected=[i for i,row in enumerate(table['rows'])
                  if gi not in hints or any(wi==hints[gi] for ri,wi in row['supports'])]
        indices.append(selected);groups.append([table['rows'][i]['bindings'] for i in selected])
    return dict(groups=groups,retained_original_row_indices=indices,
                anchors=[list(p) for p in anchors],all_raw_alternatives_and_cuts_retained=True)

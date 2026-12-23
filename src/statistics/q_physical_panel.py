"""Bounded E1113 four-cell TRAIN occurrence selection, not image adjudication."""
import hashlib

def panel(events):
    if any(r['group'] != 'f108' for r in events if r['page'] == 'f108r'):
        raise ValueError('Unexpected physical group')
    frame = [dict(r) for r in events if r['page']=='f108r' and r['role']=='INTERIOR'
             and r['base']==list('okedy') and not r['excluded']]
    ids = [(r['locus'],r['index']) for r in frame]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate occurrence')
    for r in frame:
        if type(r['q']) is not bool or type(r['y']) is not bool:
            raise ValueError('Nonboolean cell')
        r['rank'] = hashlib.sha256(f"E1113-v1|{r['locus']}|{r['index']}".encode()).hexdigest()
    frame.sort(key=lambda r:(r['rank'],r['locus'],r['index']))
    cases=[]
    for y,q in ((False,False),(False,True),(True,False),(True,True)):
        choices=[r for r in frame if (r['y'],r['q'])==(y,q)]
        cases.append(dict(slot=f"Y{int(y)}Q{int(q)}",previous_y=y,target_q=q,
                          event=choices[0] if choices else None))
    return dict(frame=frame,cases=cases)

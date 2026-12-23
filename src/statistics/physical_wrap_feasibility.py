"""Conservative interval necessary condition; typed-unit models are not input."""
def interval(value):
    if not isinstance(value,list) or len(value)!=2 or any(type(v)!=int or v<0 for v in value) or value[1]-value[0]<6:raise ValueError('Nonnegative original-pixel interval, >=6uncertainty')
    return value

def assess(panel):
    if panel.get('source_page')!='f103r' or panel.get('split')!='TRAIN':raise ValueError('Frozen page/split')
    if not panel.get('eligible_paragraph'):return dict(outcome='UNASSESSABLE_PANEL',reason='paragraph/source eligibility not established',transitions=[])
    rows=panel['rows']
    if [r['id'] for r in rows]!=['P1','P2','P3','P4','P5']:raise ValueError('All five fixed physical rows')
    if any(not r.get('endpoint_secure') or r.get('left') is None or r.get('right') is None for r in rows):return dict(outcome='UNASSESSABLE_PANEL',reason='all five span bounds required',transitions=[])
    for r in rows:interval(r['left']);interval(r['right']);assert r['left'][1]<r['right'][0]
    R=max(r['right'][0] for r in rows);span=max(r['right'][1] for r in rows)-min(r['left'][0] for r in rows);gap=(span+19)//20;spare=(span+99)//100;transitions=[]
    for left,right in zip(rows,rows[1:]):
        record=dict(from_row=left['id'],to_row=right['id'])
        if not left.get('paragraph_secure') or not right.get('paragraph_secure') or not right.get('first_word_secure') or right.get('first_word_width') is None:record.update(status='UNRESOLVED',reason='paragraph/wholeword ambiguity retained')
        else:
            w=interval(right['first_word_width']);fit=left['right'][1]+gap+w[1];threshold=R-spare;record.update(status='CLEAR_FIT' if fit<=threshold else 'NOT_CLEAR_FIT',worst_right_plus_gap_word=fit,conservative_margin_threshold=threshold,clearance=R-fit,spare_required=spare)
        transitions.append(record)
    n=sum(r['status']=='CLEAR_FIT' for r in transitions);unknown=sum(r['status']=='UNRESOLVED' for r in transitions);outcome='COMMON_MARGIN_GREEDY_WRAP_CONTRADICTED' if n>=2 else ('UNASSESSABLE_PANEL' if unknown else 'NOT_CONTRADICTED_BY_THIS_PANEL')
    return dict(outcome=outcome,R_lower=R,span_upper=span,gap_allowance=gap,spare_margin=spare,clear_fits=n,unresolved=unknown,transitions=transitions)

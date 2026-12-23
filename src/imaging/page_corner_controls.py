"""Exact corner rectangles for a provisional natural-page diagnostic."""

def corner_boxes(width,height,side=192):
    if type(width) is not int or type(height) is not int or type(side) is not int or not 1<=side<=2048 or not side<=width<=20000 or not side<=height<=20000:
        raise ValueError('Bounded original dimensions and fitting integer square side required')
    return [('top_left',[0,0,side,side]),('top_right',[width-side,0,width,side]),('bottom_left',[0,height-side,side,height]),('bottom_right',[width-side,height-side,width,height])]


def check_annotation(annotation):
    fields=('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable','apparently_writing_free_paper')
    if set(annotation)!=set(fields)|{'rationale','independent_adjudication'} or any(type(annotation[k]) is not bool for k in fields) or annotation['independent_adjudication'] is not False or not isinstance(annotation['rationale'],str) or not 1<=len(annotation['rationale'])<=600:
        raise ValueError('Complete provisional annotation and uncertainty fields required')
    if not any(annotation[k] for k in fields):raise ValueError('At least one visual qualification required')
    if annotation['apparently_writing_free_paper'] and any(annotation[k] for k in fields[:3]):raise ValueError('Apparently empty cannot erase a contradictory uncertainty/ink flag')
    return annotation.copy()

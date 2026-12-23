from tools.E285_control_spec import CASES,WORDS
def scenarios():
    out=[]
    for ci,case in enumerate(CASES):
        for removed in [None,*case['units']]:
            ids=[i for i,(spelling,unit) in enumerate(case['rules']) if unit!=removed]
            out.append(dict(case=ci,removed_unit=removed,units=case['units'],rules=tuple(case['rules'][i] for i in ids),weights=tuple(case['weights'][i] for i in ids),background=case['background']))
    return out

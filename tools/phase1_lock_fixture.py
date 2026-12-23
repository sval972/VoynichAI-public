"""Threshold and refusal checks using invented grade rows only."""
from tools.phase1_lock_held import summarize


def main():
    grade={};calls={};pred={}
    for i in range(4):
        h=str(i)
        grade[h]=["invented",i,"full","F",[0]*144]
        calls[h]=["F" if i<3 else None,None]
        pred[h]=[([0]*116+[1]*28) if i<3 else [None]*144,[None]*144]
    grade["abs"]=["other",0,"outside","I",[0]*144]
    calls["abs"]=[None,None];pred["abs"]=[[None]*144,[None]*144]
    assert summarize(grade,calls,pred)["passed"]
    calls["abs"][0]="F"
    assert not summarize(grade,calls,pred)["passed"]
    calls["abs"][0]=None
    pred["0"][0][0]=1
    assert not summarize(grade,calls,pred)["passed"]
    print("Three releases at 116/144 each pass; one false release or one at 115/144 fails.")


if __name__=="__main__":main()

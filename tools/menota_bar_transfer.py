"""Predict the exact expansion of an editorially identified bar in an unseen word."""
from collections import Counter, defaultdict
from tools.menota_restoration import BOOKS, TRAIN, observe, stratum


def context(frame):
    left,right=frame
    return stratum(frame),left[-1:] or ("^",),right[:1] or ("$",)


def winner(counts):
    # A fixed lexical tie-break avoids training-order dependence.
    return min(counts,key=lambda s:(-counts[s],s))


def learn(cases):
    tables=defaultdict(Counter)
    for frame,(_,answer) in cases.items():
        if answer is None:
            continue
        pos,last,first=context(frame)
        for key in [(pos,), (pos,last), (pos,last,first), ()]:
            tables[key][answer]+=1
    return tables


def forecast(frame,tables):
    pos,last,first=context(frame)
    baseline=winner(tables[(pos,)] or tables[()])
    for key in [(pos,last,first),(pos,last)]:
        if tables[key].total()>=5:
            return winner(tables[key]),baseline
    return baseline,baseline


def panel(training,testing):
    tables=learn(training)
    return [(f,p,y,*forecast(f,tables)) for f,(p,y) in testing.items() if f not in training]


def describe(rows):
    diffs=[r for r in rows if r[3]!=r[4]]
    return dict(n=len(rows),leaves=len({r[1] for r in rows}),different=len(diffs),
                different_leaves=len({r[1] for r in diffs}))


if __name__=="__main__":
    _,fit=observe(TRAIN,answers=True,parity=1)
    for book in (TRAIN,*BOOKS):
        _,cases=observe(book,answers=book==TRAIN)
        rows=panel(fit,cases)
        print(book,describe(rows))
        if book==TRAIN:
            print("calibration",sum(a==y for _,_,y,a,b in rows),
                  sum(b==y for _,_,y,a,b in rows),"missing",sum(y is None for _,_,y,a,b in rows))

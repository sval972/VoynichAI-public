"""Endpoint-blind cohort and fixed E2361 switch scores."""
from collections import defaultdict
from fractions import Fraction as F
from tools.e2361_support import bins, support


class Panel:
    def __init__(self, rows):
        cohort = support(rows)
        if len(cohort["groups"]) < 10 or cohort["joins"] < 90 or cohort["within"] < 250:
            raise ValueError("Insufficient masked support")
        self.groups = cohort["groups"]
        self.bins = {key:ords for key,ords in bins(rows).items() if key[0] in self.groups}
        used = {(g,p,i+d) for (g,p,_),ords in self.bins.items() for i in ords for d in (0,1)}
        self.lines = sorted((g,p,i,n) for g,p,i,n,_,_ in rows if (g,p,i) in used)
        self.counts = cohort["per_group"]

    def by_group(self, sequence):
        if len(sequence) != len(self.lines):
            raise ValueError("Missing or extra lines")
        internal = defaultdict(int)
        ends = {}
        for (g,p,i,n), labels in zip(self.lines,sequence,strict=True):
            if len(labels) != n or set(labels) - {"0","1"}:
                raise ValueError("Changed merged count or invalid symbol")
            internal[g] += sum(a != b for a,b in zip(labels,labels[1:]))
            ends[g,p,i] = (labels[0],labels[-1])
        actual = defaultdict(int)
        wrong = defaultdict(F)
        for (g,p,_),ords in self.bins.items():
            first = [ends[g,p,i+1][0] for i in ords]
            ones = first.count("1")
            for i, right in zip(ords,first,strict=True):
                left = ends[g,p,i][1]
                switch = int(left != right)
                actual[g] += switch
                unlike = ones if left == "0" else len(ords)-ones
                wrong[g] += F(unlike-switch,len(ords)-1)
        return {g:(F(internal[g],ninternal), F(actual[g],njoins),
                   (actual[g]-wrong[g])/njoins)
                for g,(njoins,ninternal) in self.counts.items()}


def means_after_omissions(by_group):
    n = len(by_group)
    totals = list(map(sum,zip(*by_group.values(),strict=True)))
    means = {"full":tuple(x/n for x in totals)}
    for g, row in by_group.items():
        means[g] = tuple((s-x)/(n-1) for s,x in zip(totals,row,strict=True))
    return means


def decision(left, right):
    table = list(left.values()) + list(right.values())
    if all(w >= F(4,5) and j >= F(4,5) and d >= F(3,20) for w,j,d in table):
        return "support"
    if any(all(row[index] < F(4,5) for row in table) for index in (0,1)):
        return "reject"
    return "inconclusive"


def evaluate(panel, views):
    if set(views) != {"ZL","IT"}:
        raise ValueError("Both registered witnesses required")
    values = {w:means_after_omissions(panel.by_group(seq)) for w,seq in views.items()}
    return decision(values["ZL"],values["IT"]), values

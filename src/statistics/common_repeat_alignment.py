"""Exact repeat localization over all minimum-edit alignments."""

from collections import defaultdict
from itertools import accumulate


class Graph:
    def __init__(self,left,right):
        n,m = len(left),len(right)
        self.width = m+1
        size = (n+1)*self.width
        self.parents = [()] * size
        self.cost = [0] * size
        self.prefix = [0] * size
        self.prefix[0] = 1
        for i in range(n+1):
            for j in range(m+1):
                node = self.node(i,j)
                if not node:
                    continue
                choices = []
                if i:
                    choices.append((node-self.width,1))
                if j:
                    choices.append((node-1,1))
                if i and j:
                    choices.append((node-self.width-1,int(left[i-1]!=right[j-1])))
                best = min(self.cost[before]+cost for before,cost in choices)
                parents = tuple(before for before,cost in choices if self.cost[before]+cost==best)
                self.parents[node] = parents
                self.cost[node] = best
                self.prefix[node] = sum(self.prefix[before] for before in parents)
        self.suffix = [0] * size
        self.suffix[-1] = 1
        for node in range(size-1,0,-1):
            if self.suffix[node]:
                for before in self.parents[node]:
                    self.suffix[before] += self.suffix[node]
        assert self.prefix[-1]==self.suffix[0]>0

    def node(self,i,j):
        return i*self.width+j

    def avoid_by_subtraction(self,blocks):
        cuts = {end:start for start,end in blocks}
        assert len(cuts)==len(blocks)
        counts = [0] * len(self.cost)
        counts[0] = 1
        for node,parents in enumerate(self.parents[1:],1):
            if not self.suffix[node]:
                continue
            counts[node] = sum(counts[p] for p in parents)
            if node in cuts:
                counts[node] -= counts[cuts[node]]
            assert 0<=counts[node]<=self.prefix[node]
        return counts

    def avoid_by_automaton(self,blocks):
        starts = dict(blocks)
        assert len(starts)==len(blocks)
        diagonal = self.width+1
        continuations = {}
        for start,end in blocks:
            for node in range(start+diagonal,end,diagonal):
                assert node not in continuations and node not in starts
                continuations[node] = end
        not_yet = [0] * len(self.cost)
        open_match = [0] * len(self.cost)
        not_yet[0] = 1
        for node,parents in enumerate(self.parents[1:],1):
            if not self.suffix[node]:
                continue
            for p in parents:
                remaining = not_yet[p]
                if node-p==diagonal:
                    if p in starts:
                        active,end = not_yet[p],starts[p]
                    else:
                        active,end = open_match[p],continuations.get(p)
                    if end==node:
                        remaining -= active
                    elif end is not None:
                        open_match[node] += active
                not_yet[node] += remaining
            assert 0<=open_match[node]<=not_yet[node]<=self.prefix[node]
        return not_yet


def locations(words):
    starts = list(accumulate(map(len,words),initial=0))
    positions = defaultdict(list)
    for i,word in enumerate(words):
        positions[word].append((i,starts[i]))
    return positions


def event_counts(graph,left,right,reverse,audit):
    source,target = locations(left),locations(right)
    events = []
    for word,occurrences in source.items():
        if len(occurrences)<2:
            continue
        blocks = {}
        for i,start in occurrences:
            matches = []
            for _,other in target.get(word,()):
                a,b = (other,start) if reverse else (start,other)
                begin = graph.node(a,b)
                end = graph.node(a+len(word),b+len(word))
                if graph.suffix[end] and graph.cost[begin]==graph.cost[end]:
                    matches.append((begin,end))
            blocks[i] = matches
        eligible = [block for matches in blocks.values() for block in matches]
        avoid = graph.avoid_by_automaton(eligible) if audit else graph.avoid_by_subtraction(eligible)
        for i,_ in occurrences[1:]:
            count = sum((graph.prefix[start]-avoid[start])*graph.suffix[end] for start,end in blocks[i])
            assert 0<=count<=graph.prefix[-1]
            events.append((i,count,len(blocks[i])))
    return sorted(events)


def shared_repeats(left,right,audit=False):
    assert all(left) and all(right)
    graph = Graph(''.join(left),''.join(right))
    one = event_counts(graph,left,right,False,audit)
    two = event_counts(graph,right,left,True,audit)
    assert sum(count for _,count,_ in one)==sum(count for _,count,_ in two)
    return graph.cost[-1],graph.prefix[-1],one,two

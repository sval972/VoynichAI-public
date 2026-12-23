"""Conservative word correspondence on every minimum literal edit path."""

from functools import cache
from itertools import accumulate

from src.statistics.common_repeat_alignment import Graph
from src.statistics.edit_seed_components import adjacent


def bridge_counter(graph, audit):
    @cache
    def count(start, end):
        a,b = divmod(start,graph.width)
        c,d = divmod(end,graph.width)
        if a>c or b>d:
            return 0
        if audit:
            ways = {end:1}
            for i in range(c,a-1,-1):
                for j in range(d,b-1,-1):
                    at = graph.node(i,j)
                    if at==start:
                        continue
                    n = ways.get(at,0)
                    if n:
                        for parent in graph.parents[at]:
                            x,y = divmod(parent,graph.width)
                            if x>=a and y>=b:
                                ways[parent] = ways.get(parent,0)+n
            return ways.get(start,0)
        ways = {start:1}
        for i in range(a,c+1):
            for j in range(b,d+1):
                at = graph.node(i,j)
                if at!=start:
                    ways[at] = sum(ways.get(parent,0) for parent in graph.parents[at])
        return ways.get(end,0)
    return count


def candidate_count(graph, bridge, first, end):
    diagonal = graph.width+1
    inside_start, inside_end = first+diagonal, end-diagonal
    if first not in graph.parents[inside_start] or inside_end not in graph.parents[end]:
        return 0
    if inside_start==end:
        return graph.prefix[first]*graph.suffix[end]
    return graph.prefix[first]*bridge(inside_start,inside_end)*graph.suffix[end]


def mapping(left,right,audit=False):
    graph = Graph(''.join(left),''.join(right))
    total = graph.prefix[-1]
    bridge = bridge_counter(graph,audit)
    x = list(accumulate(map(len,left),initial=0))
    y = list(accumulate(map(len,right),initial=0))
    pairs, left_counts, right_counts = [],[0]*len(left),[0]*len(right)
    for i,a in enumerate(left):
        for j,b in enumerate(right):
            if (len(a)==1)!=(len(b)==1):
                continue
            start,end = graph.node(x[i],y[j]),graph.node(x[i+1],y[j+1])
            if graph.suffix[end]:
                n = candidate_count(graph,bridge,start,end)
                if n:
                    pairs.append((i,j,n))
                    left_counts[i] += n
                    right_counts[j] += n
    assert max(left_counts)<=total and max(right_counts)<=total
    guaranteed = [(i,j) for i,j,n in pairs if n==total]
    assert len({i for i,_ in guaranteed})==len({j for _,j in guaranteed})==len(guaranteed)
    assert [j for _,j in guaranteed]==sorted(j for _,j in guaranteed)
    return graph.cost[-1],total,pairs,guaranteed


def relation(first,second,units_a,units_b,audit=False):
    if first==second:
        assert units_a==units_b
        return 'EXACT'
    if units_a==units_b:
        return 'OTHER'
    if audit:
        from src.statistics.abbreviation_near_pairs import distance_class
        near = distance_class(first,second,True)==distance_class(units_a,units_b,True)==1
    else:
        near = adjacent(first,second) and adjacent(units_a,units_b)
    return 'NEAR' if near else 'OTHER'

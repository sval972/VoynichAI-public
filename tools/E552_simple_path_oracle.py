"""Tiny complete simple-path oracle, independent of production Dijkstra."""
def enumerate_paths(start,end,connectivity):
    graph={i:[] for i in range(6)}
    for a in graph:
        for b in graph:
            dx=abs(a%3-b%3);dy=abs(a//3-b//3)
            if a!=b and max(dx,dy)<=1 and (connectivity==8 or dx+dy==1):graph[a].append(b)
    paths=[]
    def visit(node,path):
        if node==end:paths.append(tuple(path));return
        for nxt in graph[node]:
            if nxt not in path:visit(nxt,path+[nxt])
    visit(start,[start]);return paths

"""Explicit synthetic symmetric arch and six j placements; no source loading."""
def line(points,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1];n=max(abs(dx),abs(dy))
    for i in range(n+1):
        x=a[0]+round(dx*i/max(1,n));y=a[1]+round(dy*i/max(1,n));points.add((x,y))

def arch():
    f=set()
    for y in range(16,68):
        for x in range(29,68):
            d=(x-48)**2+(y-35)**2
            if (y<=35 and 13**2<=d<=15**2) or (35<=y<=63 and x in [33,34,62,63]):f.add((x,y))
    return f

def fixtures():
    specs=[(1,33,61,'left'),(2,33,42,'left'),(3,41,22,'left'),(4,55,22,'right'),(5,63,42,'right'),(6,63,61,'right')];out=[]
    for slot,x,y,side in specs:
        f=arch();j=set()
        if side=='left':line(j,(x-8,y-5),(x,y));line(j,(x,y),(x-8,y+5));hint=[x-11,y-8,x+3,y+9]
        else:line(j,(x,y-5),(x+8,y));line(j,(x+8,y),(x,y+5));hint=[x-3,y-8,x+12,y+9]
        f|=j
        out.append(dict(slot=slot,whole=[0,0,96,96],body_hint=[29,16,68,68],affix_hint=hint,foreground=[list(p) for p in sorted(f)],known_synthetic_not_source=True))
    return out

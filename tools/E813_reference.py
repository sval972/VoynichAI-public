"""Independent scan-based reflection and hinted-axis measurement."""
def valid_box(b):
    if not isinstance(b,list) or len(b)!=4 or any(type(z)!=int for z in b):raise ValueError('box types')
    if b[2]<=b[0] or b[3]<=b[1]:raise ValueError('box area')

def member(x,y,b):return x>=b[0] and x<b[2] and y>=b[1] and y<b[3]

def paired(points,hint,axis2):
    found=set()
    for y in range(hint[1],hint[3]):
        for x in range(hint[0],hint[2]):
            other=axis2-x
            if x!=other and member(other,y,hint) and (x,y) in points and (other,y) in points:found.add((x,y))
    return found

def residual(points,axis2):
    result=set()
    for x,y in points:
        if not any(a==axis2-x and b==y for a,b in points):result.add((x,y))
    return result

def foreground(raster,threshold):
    if type(threshold)!=int or threshold not in (128,64,192):raise ValueError('cutoff')
    valid_box(raster['whole']);b=raster['whole'];mode=raster['mode'];rows=raster['pixels']
    if mode not in ('L','RGB') or not isinstance(rows,list) or len(rows)!=b[3]-b[1]:raise ValueError('image rows')
    answer=set()
    for j in range(b[3]-b[1]):
        if not isinstance(rows[j],list) or len(rows[j])!=b[2]-b[0]:raise ValueError('image columns')
        for i in range(b[2]-b[0]):
            v=rows[j][i]
            if mode=='L':
                if type(v)!=int or v<0 or v>255:raise ValueError('sample')
                take=v<threshold
            else:
                if not isinstance(v,list) or len(v)!=3 or any(type(z)!=int or z<0 or z>255 for z in v):raise ValueError('triplet')
                take=v[0]+v[1]+v[2]<threshold+threshold+threshold
            if take:answer.add((b[0]+i,b[1]+j))
    return answer

def analyze(points,whole,body_hint,affix_hint):
    for b in (whole,body_hint,affix_hint):valid_box(b)
    for b in (body_hint,affix_hint):
        if b[0]<whole[0] or b[1]<whole[1] or b[2]>whole[2] or b[3]>whole[3]:raise ValueError('outer box')
    if body_hint[2]-body_hint[0]<9 or body_hint[3]-body_hint[1]<9:raise ValueError('small reference')
    if not isinstance(points,set):raise ValueError('set')
    for p in points:
        if not isinstance(p,tuple) or len(p)!=2 or any(type(z)!=int for z in p) or not member(p[0],p[1],whole):raise ValueError('point')
    sortpoints=lambda ps:[list(p) for p in sorted(ps)]
    boundary=0
    for x,y in points:
        if x==whole[0] or x==whole[2]-1 or y==whole[1] or y==whole[3]-1:boundary+=1
    r={'status':'ABSTAIN','reason':None,'whole':whole,'body_hint':body_hint,'affix_hint':affix_hint,'foreground':sortpoints(points),'border_count':boundary,'axis_scores':[],'axis2':None,'matched':[],'paired_bounds':None,'paired_spans':None,'residual':[],'left_count':0,'right_count':0,'dominant_side':None,'dominant_residual':[],'relative_centroid':None,'level':None,'slot':None,'affix_hint_count':0,'complete_ownership':False}
    if boundary:r['reason']='INCOMPLETE_SUPPORT';return r
    # Enumerate all possible doubled axes; select middle-third candidates by inequalities.
    a,b=body_hint[0],body_hint[2];center=a+b-1;span=b-a-1
    for k in range(2*a,2*b-1):
        d=k-2*a
        if 3*d<2*span or 3*d>4*span:continue
        r['axis_scores'].append({'axis2':k,'paired_count':len(paired(points,body_hint,k)),'center_distance2':abs(center-k)})
    ranked=sorted(r['axis_scores'],key=lambda row:(-row['paired_count'],row['center_distance2'],row['axis2']));axis=ranked[0]['axis2'];r['axis2']=axis;common=paired(points,body_hint,axis);r['matched']=sortpoints(common)
    if len(common)<16:r['reason']='REFERENCE_NOT_READY';return r
    lowx=min(p[0] for p in common);highx=max(p[0] for p in common);lowy=min(p[1] for p in common);highy=max(p[1] for p in common)
    r['paired_bounds']=[lowx,lowy,highx+1,highy+1];r['paired_spans']=[highx-lowx,highy-lowy]
    if highx-lowx<8 or highy-lowy<8:r['reason']='REFERENCE_NOT_READY';return r
    # Scan an explicit binary grid, rather than testing inverse points in producer loop.
    grid=[[False]*(whole[2]-whole[0]) for _ in range(whole[3]-whole[1])]
    for x,y in points:grid[y-whole[1]][x-whole[0]]=True
    extras=set()
    for j,row in enumerate(grid):
        for i,on in enumerate(row):
            if not on:continue
            x=i+whole[0];y=j+whole[1];mirror=axis-x
            if mirror<whole[0] or mirror>=whole[2] or not grid[j][mirror-whole[0]]:extras.add((x,y))
    r['residual']=sortpoints(extras)
    if len(extras)<4:r['reason']='NO_RESIDUAL';return r
    counts=[sum(2*x<axis for x,y in extras),sum(2*x>axis for x,y in extras)];r['left_count'],r['right_count']=counts
    if max(counts)*4<len(extras)*3:r['reason']='NO_DOMINANT_SIDE';return r
    choose=0 if counts[0]>counts[1] else 1;side=('left','right')[choose];selected={(x,y) for x,y in extras if (2*x<axis if choose==0 else 2*x>axis)}
    r['dominant_side']=side;r['dominant_residual']=sortpoints(selected);top=sum(p[1] for p in selected)-len(selected)*lowy;bottom=len(selected)*(highy-lowy);r['relative_centroid']={'numerator':top,'denominator':bottom}
    if top*3<bottom:level='upper'
    elif top*3>bottom*2:level='lower'
    else:level='middle'
    lookup=[('left','lower',1),('left','middle',2),('left','upper',3),('right','upper',4),('right','middle',5),('right','lower',6)];slot=next(n for s,l,n in lookup if s==side and l==level)
    hit=0
    for x,y in selected:
        if member(x,y,affix_hint):hit+=1
    r.update(status='MEASURED',reason=None,level=level,slot=slot,affix_hint_count=hit,complete_ownership=hit*2>=len(selected));return r

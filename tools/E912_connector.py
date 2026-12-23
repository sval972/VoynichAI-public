"""A: row scan and local flood fill; no source images or character inference."""
def validate(mask,depth,connectivity):
 if type(mask)is not list or not 1<=len(mask)<=16:raise ValueError('height')
 if any(type(r)is not list for r in mask):raise ValueError('rows')
 w=len(mask[0])
 if not 1<=w<=16 or any(len(r)!=w or any(type(v)is not int or v not in (0,1)for v in r)for r in mask):raise ValueError('binary rectangle')
 if type(depth)is not int or depth not in (2,3)or type(connectivity)is not int or connectivity not in (4,8):raise ValueError('condition')
 return w,len(mask)

def measure(mask,depth,connectivity):
 w,h=validate(mask,depth,connectivity);candidates=[];score=0
 moves=[(-1,0),(1,0),(0,-1),(0,1)]
 if connectivity==8:moves +=[(-1,-1),(-1,1),(1,-1),(1,1)]
 for y in range(h-depth):
  x=0
  while x<w:
   if not mask[y][x]:x+=1;continue
   left=x
   while x<w and mask[y][x]:x+=1
   right=x
   if right-left<3:continue
   remaining={(xx,yy)for yy in range(y+1,y+depth+1)for xx in range(left,right)if mask[yy][xx]}
   branches=[]
   while remaining:
    seed=min(remaining,key=lambda p:(p[1],p[0]));remaining.remove(seed);stack=[seed];group=[seed]
    while stack:
     xx,yy=stack.pop()
     for dx,dy in moves:
      p=(xx+dx,yy+dy)
      if p in remaining:remaining.remove(p);stack.append(p);group.append(p)
    if any(p[1]==y+1 for p in group)and any(p[1]==y+depth for p in group):branches.append(sorted(yy*w+xx for xx,yy in group))
   branches.sort();candidates.append([y,left,right,branches]);score+=len(branches)>=2
 return score,candidates

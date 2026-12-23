from pathlib import Path
def rectangle(box,size):
    if len(box)!=4 or any(type(v) is not int for v in box):raise ValueError('Integer rectangle required')
    x,y,a,b=box;w,h=size
    if not(0<=x<a<=w and 0<=y<b<=h):raise ValueError('Rectangle outside image')
    return tuple(box)
def destination(root,name):
    base=(Path(root)/'results/E778/v1').resolve();p=(base/name).resolve()
    if Path(name).is_absolute() or p==base or not p.is_relative_to(base):raise ValueError('Outside output scope')
    if p.exists():raise FileExistsError(p)
    return p

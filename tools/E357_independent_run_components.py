"""Independent row-run/union-find route, no production image-analysis imports."""
def row_run_components(mask,width,height,connectivity):
    runs=[];parents=[];previous=[]
    def find(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    def union(a,b):
        aa,bb=find(a),find(b)
        if aa!=bb:parents[aa]=bb
    for y in range(height):
        current=[];x=0
        while x<width:
            if mask[y*width+x]==0:x+=1;continue
            left=x
            while x<width and mask[y*width+x]==1:x+=1
            right=x;idx=len(runs);runs.append((y,left,right));parents.append(idx);current.append(idx)
            for old in previous:
                _,a,b=runs[old]
                touch=(left<b and a<right) if connectivity==4 else (left<=b and a<=right)
                if touch:union(idx,old)
        previous=current
    grouped={}
    for i,(y,left,right) in enumerate(runs):grouped.setdefault(find(i),[]).extend(range(y*width+left,y*width+right))
    out=[]
    for pixels in grouped.values():
        pixels.sort();xs=[i%width for i in pixels];ys=[i//width for i in pixels]
        out.append(dict(area=len(pixels),bbox=[min(xs),min(ys),max(xs)+1,max(ys)+1],pixels=pixels))
    return sorted(out,key=lambda c:(c['bbox'],c['area'],c['pixels']))

def scalar_gray(rgb):
    r,g,b=rgb
    numerator=r*299+g*587+b*114
    quotient,remainder=divmod(numerator,1000)
    return quotient+(1 if remainder>=500 else 0)

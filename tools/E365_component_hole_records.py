"""Exact component-to-bbox topology adapter, no classification."""
from tools.E364_digital_holes import holes
def isolate(component,source_width,source_height):
    if any(type(v) is not int or v<1 for v in (source_width,source_height)):raise ValueError('positive source geometry')
    p=component['pixels'];box=component['bbox']
    if not p or len(p)!=component['area'] or len(set(p))!=len(p) or any(type(v) is not int or not 0<=v<source_width*source_height for v in p):raise ValueError('valid bounded distinct pixels')
    xs=[v%source_width for v in p];ys=[v//source_width for v in p]
    if box!=[min(xs),min(ys),max(xs)+1,max(ys)+1]:raise ValueError('exact source bbox required')
    x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;mask=bytearray(w*h)
    for v in p:mask[(v//source_width-y0)*w+v%source_width-x0]=1
    return mask,w,h
def source_holes(component,source_width,source_height,connectivity):
    mask,w,h=isolate(component,source_width,source_height);x0,y0,_,_=component['bbox'];out=[]
    for c in holes(mask,w,h,connectivity):
        ps=sorted((p//w+y0)*source_width+p%w+x0 for p in c['pixels']);b=c['bbox']
        out.append(dict(area=c['area'],bbox=[b[0]+x0,b[1]+y0,b[2]+x0,b[3]+y0],pixels=ps))
    return out

"""Exact main-page pixels within a predeclared approved source envelope."""
def extract_page(image,envelope):
    if image.mode!='RGB':raise ValueError('Require unchanged RGB source')
    if not isinstance(envelope,(list,tuple)) or len(envelope)!=4 or any(type(v) is not int for v in envelope):raise ValueError('Integer source envelope required')
    left,top,right,bottom=envelope
    if not (0<=left<right<=image.width and 0<=top<bottom<=image.height):raise ValueError('Envelope outside source')
    return image.crop(tuple(envelope))

def source_rectangle(rectangle,envelope):
    if len(rectangle)!=4 or any(type(v) is not int for v in rectangle):raise ValueError('Integer view rectangle required')
    l,t,r,b=rectangle;x,y,xx,yy=envelope
    if not (0<=l<r<=xx-x and 0<=t<b<=yy-y):raise ValueError('Rectangle outside approved view')
    return [l+x,t+y,r+x,b+y]

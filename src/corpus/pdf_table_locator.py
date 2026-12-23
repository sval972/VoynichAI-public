"""Font-aware documentary labels and explicit Form-to-page affine coordinates.

No generic PDF-string Unicode heuristics; glyph identities remain raw bytes.
Coordinates are locators, not segmentation or physical glyph evidence.
"""
IDENTITY=(1.,0.,0.,1.,0.,0.)

def compose(outer,inner):
    a,b,c,d,e,f=outer;g,h,i,j,k,l=inner
    return [a*g+c*h,b*g+d*h,a*i+c*j,b*i+d*j,a*k+c*l+e,b*k+d*l+f]

def point(matrix,x,y):
    a,b,c,d,e,f=matrix
    return [a*x+c*y+e,b*x+d*y+f]

def pixel_origin(outer,local_cm,tm,height=792.,dpi=160.):
    x,y=point(compose(outer,local_cm),tm[4],tm[5])
    return [x*dpi/72.,(height-y)*dpi/72.]

def decode_label(raw,encoding,to_unicode):
    """Decode only explicit single-byte maps or Identity-H's fixed units.

    Input encoding/maps are the actual font's pypdf get_encoding outputs.
    Missing Identity-H ToUnicode mappings remain unknown, never glyph values.
    """
    if isinstance(encoding,dict):
        if any(b not in encoding for b in raw):raise ValueError('Unmapped label byte')
        text=''.join(encoding[b] for b in raw)
        return ''.join(to_unicode.get(c,c) for c in text)
    if encoding=='utf-16-be':
        if len(raw)%2:raise ValueError('Incomplete two-byte label unit')
        units=[chr(int.from_bytes(raw[i:i+2],'big')) for i in range(0,len(raw),2)]
        if any(c not in to_unicode for c in units):raise ValueError('Missing Identity-H ToUnicode label')
        return ''.join(to_unicode[c] for c in units)
    raise ValueError('Undeclared label encoding')

def cell_at(x,y,xs,ys):
    col=next((i for i in range(len(xs)-1) if xs[i]<=x<xs[i+1]),None)
    row=next((i for i in range(len(ys)-1) if ys[i]<=y<ys[i+1]),None)
    return None if row is None or col is None else (row,col)

"""Conservative PDF paint sidecars; white paint never implies invisibility."""
from copy import deepcopy
I=[1.,0.,0.,1.,0.,0.]
def multiply(a,b):
    return [a[0]*b[0]+a[2]*b[1],a[1]*b[0]+a[3]*b[1],a[0]*b[2]+a[2]*b[3],a[1]*b[2]+a[3]*b[3],a[0]*b[4]+a[2]*b[5]+a[4],a[1]*b[4]+a[3]*b[5]+a[5]]
def transform_box(box,matrix):
    x0,y0,x1,y1=box;a,b,c,d,e,f=matrix;points=[(a*x+c*y+e,b*x+d*y+f) for x in [x0,x1] for y in [y0,y1]]
    return [min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points)]
def intersect(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
    return [0.,0.,0.,0.] if x0>=x1 or y0>=y1 else [x0,y0,x1,y1]
def disjoint(a,b):return a[0]>=a[2] or a[1]>=a[3] or b[0]>=b[2] or b[1]>=b[3] or a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1]

class PaintState:
    def __init__(self,state=None):
        self.state=deepcopy(state) if state is not None else dict(cm=I[:],clip_enclosing_box=[0.,0.,612.,792.],clip_uncertainties=[],fill=['GRAY',[0.]],stroke=['GRAY',[0.]],fill_alpha=1.,stroke_alpha=1.,blend='Normal',softmask='None',transparency_qualified=True,text_render_mode=0,font_resource=None,font_size=0.,horizontal_scale=1.,text_rise=0.,font_geometry_qualified=True)
        self.stack=[];self.rectangles=[];self.path_unknown=False;self.pending_clip=False;self.pending_text_clip=False
    def extgstate(self,d):
        if '/ca' in d:self.state['fill_alpha']=float(d['/ca'])
        if '/CA' in d:self.state['stroke_alpha']=float(d['/CA'])
        if '/BM' in d:self.state['blend']=str(d['/BM']).lstrip('/')
        if '/SMask' in d:self.state['softmask']=str(d['/SMask'])
        self.state['transparency_qualified']=self.state['blend']=='Normal' and self.state['softmask'] in ['None','/None']
        if '/Font' in d:self.state['font_geometry_qualified']=False
    def step(self,op,args):
        s=self.state
        if op==b'q':self.stack.append(deepcopy(s))
        elif op==b'Q':
            if not self.stack:raise ValueError('Unbalanced PDFgraphicsstate')
            self.state=self.stack.pop()
        elif op==b'cm':s['cm']=multiply(s['cm'],list(map(float,args)))
        elif op==b'Tf':s['font_resource']=str(args[0]);s['font_size']=float(args[1]);s['font_geometry_qualified']=True
        elif op==b'Tz':s['horizontal_scale']=float(args[0])/100
        elif op==b'Ts':s['text_rise']=float(args[0])
        elif op==b'Tr':s['text_render_mode']=int(args[0])
        elif op in [b'g',b'G',b'rg',b'RG',b'k',b'K']:
            key='fill' if op in [b'g',b'rg',b'k'] else 'stroke';space='GRAY' if op.lower()==b'g' else 'RGB' if op.lower()==b'rg' else 'CMYK';s[key]=[space,list(map(float,args))]
        elif op in [b'cs',b'CS',b'sc',b'SC',b'scn',b'SCN']:s['fill' if op in [b'cs',b'sc',b'scn'] else 'stroke']=['UNQUALIFIED_COLORSPACE',[str(a) for a in args]]
        elif op==b're':
            x,y,w,h=map(float,args);self.rectangles.append(transform_box([x,y,x+w,y+h],s['cm']))
        elif op in [b'm',b'l',b'c',b'v',b'y',b'h']:self.path_unknown=True
        elif op in [b'W',b'W*']:self.pending_clip=True
        elif op in [b'n',b'S',b's',b'f',b'F',b'f*',b'B',b'B*',b'b',b'b*']:
            if self.pending_clip:
                if self.path_unknown:s['clip_uncertainties'].append('UNSUPPORTED_PATH_KEPT_PRIOR_ENCLOSURE')
                elif not self.rectangles:s['clip_enclosing_box']=[0.,0.,0.,0.]
                else:
                    box=[min(r[0] for r in self.rectangles),min(r[1] for r in self.rectangles),max(r[2] for r in self.rectangles),max(r[3] for r in self.rectangles)];s['clip_enclosing_box']=intersect(s['clip_enclosing_box'],box)
            self.rectangles=[];self.path_unknown=False;self.pending_clip=False
        elif op==b'ET' and self.pending_text_clip:s['clip_uncertainties'].append('GLYPH_CLIP_KEPT_PRIOR_ENCLOSURE');self.pending_text_clip=False
    def note_text(self):
        if self.state['text_render_mode'] in [4,5,6,7]:self.pending_text_clip=True

def classify_nonpaint(state,glyph_box=None,glyph_geometry_qualified=False):
    mode=state['text_render_mode']
    if mode in [3,7]:return 'CERTIFIED_NONPAINTING_TEXT_MODE'
    channels=['fill_alpha'] if mode in [0,4] else ['stroke_alpha'] if mode in [1,5] else ['fill_alpha','stroke_alpha'] if mode in [2,6] else []
    if channels and state['transparency_qualified'] and all(state[k]==0 for k in channels):return 'CERTIFIED_ZERO_PAINT_OPACITY'
    # Outline bounds enclose filled ink, not the additional extent of strokes.
    if mode in [0,4] and glyph_geometry_qualified and glyph_box is not None and state['font_geometry_qualified'] and disjoint(glyph_box,state['clip_enclosing_box']):return 'CERTIFIED_GLYPH_OUTSIDE_ENCLOSING_CLIP'
    return 'POSSIBLY_PAINTED_OR_UNQUALIFIED'

def font_glyph_page_box(bounds,em,state,text_matrix):
    scale=[state['font_size']*state['horizontal_scale']/em,0.,0.,state['font_size']/em,0.,state['text_rise']]
    return transform_box(bounds,multiply(state['cm'],multiply(text_matrix,scale)))

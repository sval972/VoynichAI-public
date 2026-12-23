"""Independent bounded stdlib float64 scoring of retained float32 embeddings."""
import struct,math,hashlib
def matrix(raw,rows,cols):
 if type(rows)is not int or type(cols)is not int or not 1<=rows<=32 or not 1<=cols<=512 or type(raw)is not bytes or len(raw)!=rows*cols*4:raise ValueError('EXACT_F32_MATRIX_SIZE')
 values=struct.unpack('<'+str(rows*cols)+'f',raw)
 if not all(math.isfinite(v) for v in values):raise ValueError('FINITE_EMBEDDINGS')
 return [list(values[i*cols:(i+1)*cols]) for i in range(rows)]
def cosine(images,texts):
 def unit(row):
  if not row or not all(type(v)in [int,float] and math.isfinite(v) for v in row):raise ValueError('FINITE_VECTOR')
  norm=math.sqrt(math.fsum(float(v)*float(v) for v in row))
  if norm==0 or not math.isfinite(norm):raise ValueError('NONZERO_FINITE_NORM')
  return [float(v)/norm for v in row]
 if not images or not texts or not all(len(v)==len(images[0]) for v in images+texts):raise ValueError('EQUAL_VECTOR_DIMENSIONS')
 a=[unit(row) for row in images];b=[unit(row) for row in texts];return [[math.fsum(x*y for x,y in zip(row,col)) for col in b] for row in a]
def row_order(plates):
 if len(plates)!=4 or len(set(plates))!=4 or any(type(p)is not int for p in plates):raise ValueError('FIXED_FOUR_PLATES')
 semantic=[dict(condition=c,plate=p) for c in ['RAW','MASKED','TEXT_ONLY'] for p in plates]+[dict(condition='BLANK',plate=None)]
 return [dict(recipe=r,**s) for r in ['PRIMARY','SECONDARY'] for s in semantic]
def decisions(scores,plates,margin=1e-7):
 order=row_order(plates)
 if len(scores)!=26 or type(margin)not in [float,int] or margin<0:raise ValueError('SCORE_ROWS_OR_MARGIN')
 rows=[]
 for label,values in zip(order,scores):
  if len(values)!=4 or any(type(x)not in [float,int] or not math.isfinite(x) or abs(x)>1.00001 for x in values):raise ValueError('FINITE_FOUR_COSINES')
  ranked=sorted(range(4),key=lambda i:(-values[i],i));first,second=ranked[:2];gap=values[first]-values[second];unique=gap>margin;correct=None if label['plate']is None else bool(unique and plates[first]==label['plate']);rows.append(dict(**label,top1_plate=plates[first],margin=gap,unique=unique,correct=correct,scores=list(values)))
 primary=[r for r in rows if r['recipe']=='PRIMARY' and r['condition']in ['RAW','MASKED']];return dict(rows=rows,primary_pass=len(primary)==8 and all(r['correct']is True for r in primary),counts={c:sum(r['correct']is True for r in rows if r['recipe']=='PRIMARY' and r['condition']==c) for c in ['RAW','MASKED','TEXT_ONLY']})
def maxabs(a,b):
 if len(a)!=len(b) or any(len(x)!=len(y) for x,y in zip(a,b)):raise ValueError('MATRIX_SHAPE_AGREEMENT')
 return max((abs(x-y) for u,v in zip(a,b) for x,y in zip(u,v)),default=0.)
def payload(raw,shape):return dict(shape=shape,bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),dtype='LE_F32',finite_checked=True)

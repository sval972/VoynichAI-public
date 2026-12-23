from collections import Counter,defaultdict
import hashlib
from tools.E991_ledger_io import canonical
class Stats:
 def __init__(self):self.records=self.strokes=self.points=self.duplicates=self.negative=0;self.matrix=Counter();self.characters=set();self.by_writer=defaultdict(set)
 def add(self,row):
  h=row['header'];w=h['writer_number'];c=h['codepoint'];self.records+=1;self.matrix[w,c,h['repetition']]+=1;self.characters.add(c);self.by_writer[w].add(c);self.strokes+=len(row['strokes'])
  for s in row['strokes']:
   pts=s['points'];self.points+=len(pts);self.negative+=sum(int(p[0]<0)+int(p[1]<0)for p in pts);self.duplicates+=sum(a[:2]==b[:2]for a,b in zip(pts,pts[1:]))
 def finish(self,p):
  writers=sorted(r['writer_number']for r in p['TRAIN_writer_declaration']);chars=sorted(self.characters);reps=p['expected_repetitions'];conditions=dict(expected_records=self.records==p['expected_records'],fixed_TRAIN_writers=sorted(self.by_writer)==writers,expected_characters=len(chars)==p['expected_characters'],all_writers_same_character_set=all(self.by_writer.get(w,set())==self.characters for w in writers),exact_repetition_matrix=all(self.matrix[w,c,r]==1 for w in writers for c in chars for r in reps)and all(r in reps for _,_,r in self.matrix));matrix=[[w,c,r,n]for (w,c,r),n in sorted(self.matrix.items())]
  return dict(records=self.records,writers=len(self.by_writer),characters=len(chars),strokes=self.strokes,points=self.points,consecutive_duplicate_points=self.duplicates,negative_coordinate_tokens=self.negative,matrix_rows=len(matrix),matrix_SHA256=hashlib.sha256(canonical(matrix)).hexdigest(),conditions=conditions,primary=all(conditions.values()),secondary=self.duplicates>0)

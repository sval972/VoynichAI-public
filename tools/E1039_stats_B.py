import hashlib
from tools.E991_ledger_io import canonical
class Stats:
 def __init__(self):self.number=0;self.group_total=0;self.point_total=0;self.repeated=0;self.below_zero=0;self.table={};self.letters=[]
 def add(self,row):
  self.number+=1;h=row['header'];w=h['writer_number'];c=h['codepoint'];r=h['repetition']
  if c not in self.letters:self.letters.append(c)
  writer=self.table.setdefault(w,{});label=writer.setdefault(c,{});label[r]=label.get(r,0)+1
  for stroke in row['strokes']:
   self.group_total+=1;previous=None
   for point in stroke['points']:
    self.point_total+=1
    if point[0]<0:self.below_zero+=1
    if point[1]<0:self.below_zero+=1
    now=(point[0],point[1])
    if previous is not None and now==previous:self.repeated+=1
    previous=now
 def finish(self,p):
  wanted=sorted(d['writer_number']for d in p['TRAIN_writer_declaration']);chars=sorted(self.letters);same=True;matrix_ok=True
  for w in wanted:
   if sorted(self.table.get(w,{}))!=chars:same=False
   for c in chars:
    values=self.table.get(w,{}).get(c,{})
    if sorted(values)!=p['expected_repetitions']or any(n!=1 for n in values.values()):matrix_ok=False
  matrix=[]
  for w in sorted(self.table):
   for c in sorted(self.table[w]):
    for r,n in sorted(self.table[w][c].items()):matrix.append([w,c,r,n])
  conditions=dict(expected_records=self.number==p['expected_records'],fixed_TRAIN_writers=sorted(self.table)==wanted,expected_characters=len(chars)==p['expected_characters'],all_writers_same_character_set=same,exact_repetition_matrix=matrix_ok)
  return dict(records=self.number,writers=len(self.table),characters=len(chars),strokes=self.group_total,points=self.point_total,consecutive_duplicate_points=self.repeated,negative_coordinate_tokens=self.below_zero,matrix_rows=len(matrix),matrix_SHA256=hashlib.sha256(canonical(matrix)).hexdigest(),conditions=conditions,primary=all(conditions.values()),secondary=self.repeated>0)

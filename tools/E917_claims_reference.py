"""Independent scalar comparison, no producer/claim-validator imports."""
def check(record,text,raised=False):
 if type(record)!=dict:raise ValueError('record')
 mode=record.get('kind');rows=record.get('claims');absent=record.get('unknown_fields')
 if mode not in ('DOCUMENTARY_WINDOW','ACCESS_OR_ERROR_ONLY')or type(rows)!=list or len(rows)>20 or type(absent)!=list:raise ValueError('schema')
 allowed=('TITLE','DOI','AUTHOR','YEAR','VERSION','ROUTE','OTHER')
 used=[];high=[];present=[]
 for a in absent:
  if a not in allowed or absent.count(a)!=1:raise ValueError('absent')
 for row in rows:
  if type(row)!=dict:raise ValueError('row')
  field=row.get('field');confidence=row.get('confidence');lo=row.get('start');hi=row.get('end');quote=row.get('quote')
  if field not in allowed or confidence not in ('HIGH','MEDIUM','LOW'):raise ValueError('field')
  if type(lo)!=int or type(hi)!=int or lo<0 or hi<=lo or hi>len(text):raise ValueError('offset')
  if type(quote)!=str or len(quote)!=hi-lo:raise ValueError('quote length')
  for n,ch in enumerate(quote):
   if text[lo+n]!=ch:raise ValueError('scalar mismatch')
  for name in ('value','reason'):
   if type(row.get(name))!=str or len(row[name])==0:raise ValueError('literal text')
  value=row['value'];found=False
  for n in range(len(quote)-len(value)+1):
   if all(quote[n+j]==value[j]for j in range(len(value))):found=True;break
  if not found:raise ValueError('value not quoted')
  key=(field,lo,hi)
  if key in used or field in absent:raise ValueError('duplicate/unknown')
  used.append(key);present.append(field)
  if confidence=='HIGH':high.append(field)
 for name in allowed[:-1]:
  if name not in absent and name not in present:raise ValueError('unaccounted field')
 yes=None if raised or mode=='ACCESS_OR_ERROR_ONLY'else('TITLE'in high and'DOI'in high)
 status='NOT_READY_SOURCE_RETURN'if yes is None else'EXPLICIT_TITLE_AND_DOI'if yes else'REQUIRED_METADATA_NOT_ESTABLISHED'
 return dict(claims=len(rows),high_title='TITLE'in high,high_DOI='DOI'in high,prediction_pass=yes,P1=status,human_semantics_not_independently_certified=True)

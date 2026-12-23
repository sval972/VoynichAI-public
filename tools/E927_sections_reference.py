"""Manual scalar header parsing, no regex/producer imports."""
def section(text):
 if type(text)!=str:raise ValueError('text')
 separators=' \t\u00a0';headers=[];offset=0
 segments=text.split('\n')
 for index,segment in enumerate(segments):
  original=segment+('\n'if index<len(segments)-1 else'')
  start=offset;offset+=len(original)
  if not original.endswith('\n'):continue
  line=original[:-1]
  if line.endswith('\r'):line=line[:-1]
  if '\r'in line:continue
  if line.startswith('L'):
   p=1
   while p<len(line)and line[p]in '0123456789':p+=1
   if p==1 or p==len(line)or line[p]!=':':continue
   line=line[p+1:].lstrip(separators)
  if not line.startswith('##')or len(line)==2 or line[2]not in separators:continue
  p=2
  while p<len(line)and line[p]in separators:p+=1
  first=p
  while p<len(line)and line[p]in '0123456789':p+=1
  if p==first or(p<len(line)and line[p]not in separators):continue
  headers.append((line[first:p],start,offset))
 matches=[i for i,h in enumerate(headers)if h[0]=='5'];span=None
 if len(matches)==1:
  i=matches[0];span={'start':headers[i][2],'end':headers[i+1][1]if i+1<len(headers)else len(text)}
 return {'main5_count':len(matches),'body_span':span}

def project(pages):
 if type(pages)!=list or not 1<=len(pages)<=6:raise ValueError('pages')
 canonical={1:'I',2:'II',3:'III',4:'IV',5:'V',6:'VI',7:'VII',8:'VIII',9:'IX',10:'X',11:'XI',12:'XII',13:'XIII',14:'XIV',15:'XV',16:'XVI',17:'XVII',18:'XVIII',19:'XIX',20:'XX'};rows=[];counts=[]
 for pageindex in range(len(pages)):
  text=pages[pageindex]
  if type(text)!=str or len(text)>20000:raise ValueError('text')
  for c in text:
   if 55296<=ord(c)<=57343:raise ValueError('scalar')
  number=0;offset=0
  for lineindex,line in enumerate(text.splitlines(keepends=True),1):
   value=line.strip();dot=value.find('.');number_value=None;roman='';title=''
   if 0<len(value)<=160 and dot>=1:
    roman=value[:dot].strip(' \t');title=value[dot+1:].lstrip(' \t');matching=[n for n,r in canonical.items()if r==roman]
    if matching and 2<=len(title)<=140 and title[0]in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 \t&(),:/-'for c in title):number_value=matching[0]
   if number_value is not None:
    derived=''.join(c for c in title if not c.isspace()).casefold();flag=False
    for word in ('grpoly','database','groundtruth','annotation'):
     if word in derived:flag=True
    rows.append(dict(PDF_page=pageindex+1,line=lineindex,start=offset,end=offset+len(line),raw_line=line,Roman=roman,section_number=number_value,raw_title=title,derived_title=derived,candidate=flag));number+=1
    if number>8 or len(rows)>12:raise ValueError('rowcap')
   offset+=len(line)
  counts.append(dict(PDF_page=pageindex+1,text_scalars=len(text),recognized_headings=number))
 positions=[];keys=[]
 for index,row in enumerate(rows):
  keys.append(dict(PDF_page=row['PDF_page'],Roman=row['Roman'],derived_title=row['derived_title']))
  if row['candidate']:positions.append(index)
 choice=positions[0]if positions else None
 return dict(headings=rows,page_counts=counts,comparable_keys=keys,candidate_indices=positions,selected_key=keys[choice]if choice is not None else None,selected_occurrence_index=choice,prediction_pass=bool(positions),P1='SECTION_HEADING_POINTER_ONLY'if positions else'NO_SECTION_HEADING_POINTER')

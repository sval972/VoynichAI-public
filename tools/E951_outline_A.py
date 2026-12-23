import re
ROMANS=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']
PATTERN=re.compile(r'(?P<roman>[IVX]{1,5})[ \t]*\.[ \t]*(?P<title>[A-Z][A-Z0-9 \t&(),:/-]{1,139})',re.ASCII)
def project(pages):
 if type(pages)is not list or not 1<=len(pages)<=6:raise ValueError('pages')
 rows=[];counts=[]
 for page,text in enumerate(pages,1):
  if type(text)is not str or len(text)>20000 or any(0xd800<=ord(c)<=0xdfff for c in text):raise ValueError('text')
  offset=0;number=0
  for index,line in enumerate(text.splitlines(keepends=True),1):
   s=line.strip();m=PATTERN.fullmatch(s)if len(s)<=160 else None
   if m and m['roman']in ROMANS:
    number+=1;title=m['title'];derived=re.sub(r'\s+','',title).casefold();rows.append(dict(PDF_page=page,line=index,start=offset,end=offset+len(line),raw_line=line,Roman=m['roman'],section_number=ROMANS.index(m['roman'])+1,raw_title=title,derived_title=derived,candidate=any(key in derived for key in ['grpoly','database','groundtruth','annotation'])))
    if number>8 or len(rows)>12:raise ValueError('headings cap')
   offset+=len(line)
  counts.append(dict(PDF_page=page,text_scalars=len(text),recognized_headings=number))
 candidates=[i for i,row in enumerate(rows)if row['candidate']];keys=[dict(PDF_page=row['PDF_page'],Roman=row['Roman'],derived_title=row['derived_title'])for row in rows];selected=keys[candidates[0]]if candidates else None
 return dict(headings=rows,page_counts=counts,comparable_keys=keys,candidate_indices=candidates,selected_key=selected,selected_occurrence_index=candidates[0]if candidates else None,prediction_pass=bool(candidates),P1='SECTION_HEADING_POINTER_ONLY'if candidates else'NO_SECTION_HEADING_POINTER')

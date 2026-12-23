import hashlib
def verify(row,raw,p,ordinal,cursor,line_index):
 assert type(row)is dict and set(row)==set('ordinal start end header lines stroke_count stroke_count_lexeme stroke_count_span NUMSTROKES_span strokes'.split())and type(row['ordinal'])is int and row['ordinal']==ordinal and type(row['start'])is int and row['start']==cursor
 h=row['header'];assert set(h)==set('character codepoint UTF8_hex role site writer_number repetition WORD_span character_span session_span'.split())and type(h['character'])is str and len(h['character'])==1 and type(h['codepoint'])is int and ord(h['character'])==h['codepoint']and h['character'].encode('utf8').hex()==h['UTF8_hex']and h['role']=='trn'and type(h['writer_number'])is int and type(h['repetition'])is int and h['repetition']in p['expected_repetitions']
 sites={d['writer_number']:d['site']for d in p['TRAIN_writer_declaration']};assert h['writer_number']in sites and sites[h['writer_number']]==h['site'];assert type(row['stroke_count'])is int and 1<=row['stroke_count']<=5 and len(row['strokes'])==row['stroke_count']and len(row['lines'])==row['stroke_count']+2
 def count(text,number,maximum):
  assert type(text)is str and 1<=len(text)<=10 and all('0'<=c<='9'for c in text)and type(number)is int and 1<=number<=maximum and int(text)==number;return text.encode('ascii')
 token_lines=[[(h['WORD_span'],b'WORD'),(h['character_span'],h['character'].encode('utf8')),(h['session_span'],('trn_'+h['site']+'_W'+str(h['writer_number']).zfill(2)+'-'+str(h['repetition']).zfill(2)).encode('ascii'))],[(row['NUMSTROKES_span'],b'NUMSTROKES'),(row['stroke_count_span'],count(row['stroke_count_lexeme'],row['stroke_count'],5))]]
 for stroke in row['strokes']:
  assert set(stroke)==set('point_count count_lexeme count_span POINTS_span hash_span points'.split());n=stroke['point_count'];assert type(n)is int and len(stroke['points'])==n
  tokens=[(stroke['POINTS_span'],b'POINTS'),(stroke['count_span'],count(stroke['count_lexeme'],n,100000)),(stroke['hash_span'],b'#')]
  for point in stroke['points']:
   assert type(point)is list and len(point)==8
   for value,text,start,end in [(point[0],point[2],point[4],point[5]),(point[1],point[3],point[6],point[7])]:
    assert type(value)is int and -2147483648<=value<=2147483647 and type(text)is str;digits=text[1:]if text[:1]in ['+','-']else text;assert 1<=len(digits)<=10 and all('0'<=c<='9'for c in digits)and int(text)==value;tokens.append(([start,end],text.encode('ascii')))
  token_lines.append(tokens)
 for frame,tokens in zip(row['lines'],token_lines):
  assert set(frame)=={'line_index','start','end','ending','raw_SHA256'}and type(frame['line_index'])is int and frame['line_index']==line_index and type(frame['start'])is int and frame['start']==cursor and type(frame['end'])is int and cursor<frame['end']<=len(raw)
  part=raw[cursor:frame['end']];assert len(part)<=p['line_byte_cap']and hashlib.sha256(part).hexdigest()==frame['raw_SHA256'];ending='CRLF'if part.endswith(b'\r\n')else'LF'if part.endswith(b'\n')else'NONE';assert frame['ending']==ending and (ending!='NONE'or frame['end']==len(raw));content_end=frame['end']-(2 if ending=='CRLF'else 1 if ending=='LF'else 0);assert b'\n'not in raw[cursor:content_end]
  position=cursor
  for token_index,(span,expected)in enumerate(tokens):
   assert type(span)is list and len(span)==2 and all(type(x)is int for x in span)and position<=span[0]<span[1]<=content_end and (token_index==0 or span[0]>position)and all(x in (32,9)for x in raw[position:span[0]])and raw[span[0]:span[1]]==expected;position=span[1]
  assert all(x in (32,9)for x in raw[position:content_end]);cursor=frame['end'];line_index+=1
 assert type(row['end'])is int and row['end']==cursor and line_index<=p['line_cap'];return cursor,line_index

import html,string
from urllib.parse import urlsplit,urljoin
from tools.E1035_request import URL
def select(blocks):
 count=0;identity=[];records=[]
 for row in blocks:
  if row['kind'] in ('title','h1','h2','h3') and row['complete'] and row['text'].isascii() and row['text'].lower()=='uji pen characters (version 2)':identity.append(row['index'])
  if row['kind']!='a':continue
  count+=1;assert count<=512;literal=row['raw_href'];resolved=None;why='INCOMPLETE_OR_FIELD_CAP'
  if row['complete'] and len(row['text'])<=256 and type(literal)is str and len(literal)<=2048:
   words=[];word=''
   for c in row['text']+' ':
    if c in string.ascii_letters+string.digits+'_':word+=c
    else:
     if word:words.append(word.lower());word=''
   if 'download' not in words:why='NO_DOWNLOAD_WORD'
   elif not literal.strip() or literal.strip()[0]=='#':why='EMPTY_OR_FRAGMENT_ONLY'
   else:
    resolved=urljoin(URL,html.unescape(literal));why='UNQUALIFIED_STATIC_BUNDLE'
    try:
     value=urlsplit(resolved);normal=resolved.isascii() and all(c not in string.whitespace and ord(c)>=33 and ord(c)<=126 for c in resolved)
     normal=normal and value.scheme=='https' and value.hostname=='archive.ics.uci.edu' and value.port in (None,443) and value.username is None and value.password is None and value.query==value.fragment=='' and value.path[-4:].lower()=='.zip'
     if normal:why='ELIGIBLE_SAME_ORIGIN_ZIP_LITERAL'
    except ValueError:pass
  records.append(dict(block_index=row['index'],raw_href=literal,resolved_URL=resolved,eligible=why=='ELIGIBLE_SAME_ORIGIN_ZIP_LITERAL',reason=why))
 unique=[]
 for row in records:
  if row['eligible'] and row['resolved_URL'] not in unique:unique.append(row['resolved_URL'])
 unique.sort();return dict(identity_indices=identity,candidates=records,distinct_eligible_literals=unique,selected_literal=unique[0] if len(unique)==1 else None,primary=len(identity)>0 and len(unique)==1)

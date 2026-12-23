import re
def derive(text,title,names):
 if type(text)is not str or len(text)>20000 or any(0xd800<=ord(c)<=0xdfff for c in text):return dict(ready=False,prefix=None,features=None,reason='TEXT_CONTRACT')
 normalize=lambda s:re.sub(r'\s+','',s).casefold()
 offset=0;cut=None
 for line in text.splitlines(keepends=True):
  if normalize(line)=='i.introduction':cut=offset;break
  offset+=len(line)
 if cut is None:return dict(ready=False,prefix=None,features=None,reason='MISSING_HEADING')
 prefix=text[:cut]
 if not 0<len(prefix)<=4096:return dict(ready=False,prefix=None,features=None,reason='PREFIX_CAP')
 n=normalize(prefix);titleflag=normalize(title)in n;authors=[normalize(name)in n for name in names]
 return dict(ready=True,prefix=prefix,features=dict(title_literal_covered=titleflag,author_literal_flags=authors,prediction_pass=titleflag and all(authors)),reason='ASSESSABLE')

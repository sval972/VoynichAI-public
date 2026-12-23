def derive(text,title,names):
 if type(text)!=str or len(text)>20000:return {'ready':False,'prefix':None,'features':None,'reason':'TEXT_CONTRACT'}
 for ch in text:
  if 55296<=ord(ch)<=57343:return {'ready':False,'prefix':None,'features':None,'reason':'TEXT_CONTRACT'}
 def canon(s):return ''.join(ch for ch in s if not ch.isspace()).casefold()
 # Explicit line-boundary walk; handles Python splitlines boundaries independently.
 boundaries='\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029';begin=0;cut=None;i=0
 while i<=len(text):
  if i==len(text)or text[i]in boundaries:
   if canon(text[begin:i])=='i.introduction':cut=begin;break
   if i<len(text)and text[i]=='\r'and i+1<len(text)and text[i+1]=='\n':i+=1
   begin=i+1
  i+=1
 if cut is None:return {'ready':False,'prefix':None,'features':None,'reason':'MISSING_HEADING'}
 part=text[0:cut]
 if len(part)==0 or len(part)>4096:return {'ready':False,'prefix':None,'features':None,'reason':'PREFIX_CAP'}
 hay=canon(part);covered=canon(title)in hay;flags=[]
 for name in names:flags.append(canon(name)in hay)
 return {'ready':True,'prefix':part,'features':{'title_literal_covered':covered,'author_literal_flags':flags,'prediction_pass':covered and all(flags)},'reason':'ASSESSABLE'}

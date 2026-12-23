"""Fixed E087 views: no dictionary-dependent filtering or normalization repair."""
import unicodedata as ud
from hashlib import sha256
from collections import Counter
VIEWS={'LA':'LA_E086_ASCII26','EN':'EN_E086_ASCII26','HE':'HE_E086_FINAL'}
ALPHABETS={'LA':'abcdefghijklmnopqrstuvwxyz','EN':'abcdefghijklmnopqrstuvwxyz','HE':''.join(chr(i) for i in range(0x5d0,0x5eb))}
def isword(c):return ud.category(c)[0] in 'LM'
def assign_groups(lang,ids,forced=()):
 assert len(ids)==len(set(ids));assert set(forced)<=set(ids)
 ranked=sorted((x for x in ids if x not in forced),key=lambda x:(sha256(('E087|'+lang+'|'+x).encode()).hexdigest(),x))
 nfit,ncal=(22,7) if lang=='LA' else (194,65);assert len(ranked)==(36 if lang=='LA' else 324)
 return {x:('fit' if x in forced or x in ranked[:nfit] else 'calibration' if x in ranked[nfit:nfit+ncal] else 'evaluation') for x in ids}
def normalized(surface,lang):
 if lang=='HE':s=''.join(c for c in surface if not(ud.category(c).startswith('M') and 'HEBREW' in ud.name(c,'')))
 else:
  s=surface.lower().replace("'",'').replace('\u2019','')
  if lang=='LA':s=s.replace('\u00e6','ae').replace('\u0153','oe')
 reason=None if s and set(s)<=set(ALPHABETS[lang]) else 'empty_after_mark_removal' if not s else 'outside_fixed_alphabet'
 return s,reason

def spans(text,lang):
 if not text:return []
 flags=[isword(c) or (c in "'\u2019" and i>0 and i+1<len(text) and isword(text[i-1]) and isword(text[i+1])) for i,c in enumerate(text)]
 boundaries=[0]+[i for i in range(1,len(text)) if flags[i]!=flags[i-1]]+[len(text)];out=[]
 for j,(a,b) in enumerate(zip(boundaries,boundaries[1:])):
  surface=text[a:b];r=dict(span_index=j,start=a,end=b,surface=surface,kind='word' if flags[a] else 'delimiter')
  if flags[a]:
   target,reason=normalized(surface,lang);r.update(target=target,eligible=reason is None,reason=reason,hyphen_adjacent=bool((a and text[a-1] in '-\u2010\u2011\u2012\u2013\u2014') or (b<len(text) and text[b] in '-\u2010\u2011\u2012\u2013\u2014')))
  out.append(r)
 return out

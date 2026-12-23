"""E054 strict scoped layers for pinned OSIS, USFM and Latin verse HTML."""
import re,xml.etree.ElementTree as ET
from html.parser import HTMLParser

class ParseError(ValueError):pass

def local(e):return e.tag.rsplit('}',1)[-1]
def ensure(ok,message):
 if not ok:raise ParseError(message)
def xml_node(raw):
 ensure('<!DOCTYPE' not in raw,'DOCTYPE unsupported')
 try:return ET.fromstring(raw)
 except ET.ParseError as e:raise ParseError(str(e)) from e

def hebrew_verse(raw,start=0):
 verse=xml_node(raw);ensure(local(verse)=='verse','Not verse');words=[];events=[];text=[]
 opening=re.match(r'<verse\b[^>]*>',raw);ensure(opening is not None,'Verse opener');closing=raw.rfind('</verse>');ensure(closing>=0,'Verse closer')
 child=re.compile(r'<(?P<tag>w|seg|note)\b[^>]*(?:/>|>.*?</(?P=tag)>)',re.S)
 # Element grammar and raw direct-child matches must agree; nested alternatives stay within notes.
 matches=list(child.finditer(raw,opening.end(),closing));ensure([m.group('tag') for m in matches]==[local(e) for e in verse],'Direct child grammar mismatch');cursor=opening.end()
 for m,node in zip(matches,verse):
  ensure(not raw[cursor:m.start()].strip(),'Unexpected direct verse text');cursor=m.end();tag=local(node);item=dict(start=start+m.start(),end=start+m.end(),raw=m.group(0),attributes=dict(node.attrib),after_word=len(words)-1)
  if tag=='w':
   ensure(all(local(c)=='seg' and c.get('type')=='x-large' and not list(c) for c in node),'Unknown base word child');form=''.join(node.itertext());ensure(bool(form),'Empty base word');morph=node.get('morph','');language=morph[0] if morph and morph[0] in 'HA' else 'other' if morph else 'unknown';item.update(form=form,source_word_id=node.get('id'),morphology_language=language,ketiv=node.get('type')=='x-ketiv',nested_segments=[dict(attributes=dict(c.attrib),text=c.text or '') for c in node]);ensure(node.get('type') in [None,'x-ketiv'],'Unknown base word type');words.append(item);text.append(form)
  elif tag=='seg':
   ensure(node.get('type') in ['x-maqqef','x-paseq','x-pe','x-reversednun','x-samekh','x-sof-pasuq'] and not list(node),'Unknown boundary segment');item.update(kind='boundary_segment',text=node.text or '');events.append(item)
  else:
   ensure(node.get('type') in [None,'exegesis','alternative','variant'],'Unknown note type')
   for c in node:
    ensure(local(c) in ['catchWord','rdg'],'Unknown note child')
    if local(c)=='catchWord':ensure(not list(c),'Nested catchWord')
    else:
     ensure(c.get('type') in [None,'x-accent','x-qere'],'Unknown reading type')
     for sub in c:
      ensure(local(sub) in ['w','seg'],'Unknown reading child')
      if local(sub)=='w':ensure(all(local(z)=='seg' and z.get('type')=='x-large' for z in sub),'Unknown alternative word child')
      else:ensure(not list(sub),'Nested alternate segment')
   item.update(kind='editorial_note',readings=[dict(attributes=dict(c.attrib),xml=ET.tostring(c,encoding='unicode')) for c in node if local(c)=='rdg']);events.append(item)
 ensure(not raw[cursor:closing].strip(),'Unexpected trailing verse text');ids=[w['source_word_id'] for w in words if w['source_word_id'] is not None];ensure(len(ids)==len(set(ids)),'Duplicate base word ID in verse')
 return dict(text=' '.join(text),base_words=words,events=events,layer='OSIS direct base words joined by one space; slashes and Unicode unchanged')

MARKER=re.compile(r'\\(\+?[a-z][a-z0-9]*)(\*)?')
PARAGRAPHS={'p','q1','q2','b','m','nb'}
def note_valid(raw):
 ensure(all(MARKER.match(raw,i) is not None for i,c in enumerate(raw) if c=='\\'),'Malformed note marker')
 stack=[]
 for m in MARKER.finditer(raw):
  name,close=m.group(1),bool(m.group(2))
  ensure(name in ['fr','ft','w','+w','+wh','bk'],'Unsupported/nested footnote marker')
  if name in ['fr','ft']:ensure(not close and not stack,'Invalid note field nesting')
  elif close:ensure(bool(stack) and stack.pop()==name,'Mismatched note wrapper')
  else:stack.append(name)
 ensure(not stack,'Unclosed note wrapper')

def usfm_verse(raw,start=0):
 head=re.match(r'\\v[ \t]+([^\s]+)[ \t]*',raw);ensure(head is not None,'Missing verse anchor');segments=[];style=[]
 def segment(kind,a,b,text=''):
  ensure(b>=a,'Invalid segment span')
  if b>a:segments.append(dict(kind=kind,start=start+a,end=start+b,raw=raw[a:b],text=text))
 segment('verse_label',0,head.end());i=head.end()
 while i<len(raw):
  marker=raw.find('\\',i)
  if marker<0:segment('literal',i,len(raw),raw[i:]);i=len(raw);break
  if marker>i:segment('literal',i,marker,raw[i:marker]);i=marker
  m=MARKER.match(raw,i);ensure(m is not None,'Malformed marker');name,close=m.group(1),bool(m.group(2));end=m.end()
  if name=='f':
   ensure(not close and not style,'Unexpected footnote closer or styled-note nesting');finish=raw.find('\\f*',end);ensure(finish>=0,'Unclosed footnote');inner=raw[end:finish];note_valid(inner);segment('footnote',i,finish+3);i=finish+3
  elif name in ['w','+w']:
   ensure(not close,'Unexpected word closer');ensure(end<len(raw) and raw[end] in ' \t','Word delimiter missing');content=end+1;closer='\\'+name+'*';finish=raw.find(closer,content);ensure(finish>=0,'Unclosed word');body=raw[content:finish];ensure('\\' not in body,'Nested/malformed word');pipe=body.find('|');surface_end=content+pipe if pipe>=0 else finish;ensure(surface_end>content,'Empty word surface');segment('word_open',i,content);segment('word_surface',content,surface_end,raw[content:surface_end]);segment('word_attributes',surface_end,finish);segment('word_close',finish,finish+len(closer));i=finish+len(closer)
  elif name=='bk':
   if close:ensure(bool(style) and style.pop()=='bk','Unexpected style closer');segment('style_close',i,end);i=end
   else:ensure(not style and end<len(raw) and raw[end] in ' \t','Malformed style opener');style.append('bk');segment('style_open',i,end+1);i=end+1
  elif name in PARAGRAPHS:
   ensure(not close and not style,'Malformed paragraph marker');end+=int(end<len(raw) and raw[end] in ' \t');segment('paragraph',i,end,'\n');i=end
  elif name=='s1':
   ensure(not close and not style,'Malformed heading');finish=raw.find('\n',end);finish=len(raw) if finish<0 else finish+1;segment('section_heading',i,finish);i=finish
  else:raise ParseError('Unsupported verse marker: '+name+('*' if close else ''))
 ensure(not style,'Unclosed style');ensure(segments[0]['start']==start and segments[-1]['end']==start+len(raw),'Incomplete coverage');ensure(all(a['end']==b['start'] for a,b in zip(segments,segments[1:])),'Noncontiguous coverage')
 return dict(text=''.join(s['text'] for s in segments),segments=segments,layer='USFM literal surfaces with explicit paragraph separators; annotations separate')

class LatinBody(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.text=[];self.stack=[]
 def handle_starttag(self,tag,attrs):ensure(tag in ['a','b','font'],'Unsupported Latin inline tag');self.stack.append(tag)
 def handle_endtag(self,tag):ensure(bool(self.stack) and self.stack.pop()==tag,'Unbalanced Latin inline tag')
 def handle_data(self,data):self.text.append(data)
 def handle_comment(self,data):raise ParseError('Unexpected verse comment')
 def handle_decl(self,decl):raise ParseError('Unexpected verse declaration')
def latin_verse(raw,start=0):
 m=re.match(r'\{([0-9]+):([0-9]+)\}',raw);ensure(m is not None,'Missing Latin verse label');end=re.search(r'<BR>\s*$',raw,re.I);ensure(end is not None,'Missing Latin verse break');body=raw[m.end():end.start()];parser=LatinBody();parser.feed(body);parser.close();ensure(not parser.stack,'Unclosed Latin inline tag');return dict(text=''.join(parser.text),segments=[dict(kind='verse_label',start=start,end=start+m.end(),raw=raw[:m.end()],text=''),dict(kind='html_surface',start=start+m.end(),end=start+end.start(),raw=body,text=''.join(parser.text)),dict(kind='verse_break',start=start+end.start(),end=start+len(raw),raw=raw[end.start():],text='')],layer='HTML verse body with entities decoded; orthography unchanged')

def parse_book(raw,candidate,book):
 blocks=[]
 if candidate=='Hebrew':
  whole=xml_node(raw);matches=list(re.finditer(r'<verse\b[^>]*>.*?</verse>',raw,re.S));ensure(len(matches)==sum(local(e)=='verse' for e in whole.iter()),'OSIS verse coverage')
  for m in matches:
   node=xml_node(m.group(0));id=node.attrib.get('osisID');ensure(id is not None,'Missing OSIS ID');blocks.append(dict(id=id,start=m.start(),end=m.end(),raw=m.group(0),**hebrew_verse(m.group(0),m.start())))
 elif candidate in ['Arabic','English']:
  ensure(re.match(r'\\id\s+'+re.escape(book)+r'\b',raw) is not None,'Wrong USFM book');markers=list(re.finditer(r'^\\([cv])\s+(\S+)',raw,re.M));chapter=None
  for i,m in enumerate(markers):
   if m.group(1)=='c':chapter=m.group(2);continue
   ensure(chapter is not None,'Verse before chapter');end=markers[i+1].start() if i+1<len(markers) else len(raw);block=raw[m.start():end];blocks.append(dict(id=book+'.'+chapter+'.'+m.group(2),start=m.start(),end=end,raw=block,**usfm_verse(block,m.start())))
 elif candidate=='Latin':
  for m in re.finditer(r'\{([0-9]+):([0-9]+)\}',raw):
   end=re.search(r'<BR>',raw[m.end():],re.I);ensure(end is not None,'Missing Latin verse break');stop=m.end()+end.end();block=raw[m.start():stop];blocks.append(dict(id=book+'.'+m.group(1)+'.'+m.group(2),start=m.start(),end=stop,raw=block,**latin_verse(block,m.start())))
 else:raise ParseError('Unsupported candidate')
 ensure(bool(blocks),'No verse records');ensure(len({b['id'] for b in blocks})==len(blocks),'Duplicate verse IDs');outside=[];cursor=0
 for b in blocks:
  ensure(b['start']>=cursor,'Overlapping verses')
  if b['start']>cursor:outside.append(dict(start=cursor,end=b['start'],raw=raw[cursor:b['start']],kind='outside_verse'))
  cursor=b['end']
 if cursor<len(raw):outside.append(dict(start=cursor,end=len(raw),raw=raw[cursor:],kind='outside_verse'))
 return blocks,outside

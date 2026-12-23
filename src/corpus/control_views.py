"""E055 explicit orthographic views; no Unicode normalization."""
import unicodedata as ud
VIEWS={'Hebrew':['HE_FINAL','HE_FOLDED'],'Arabic':['AR_LETTERS'],'Latin':['LA_LITERAL','LA_EXPANDED','LA_ABJAD'],'English':['EN_LETTERS','EN_ABJAD']}
ROLES={'GEN':'fit','EXO':'fit','LEV':'calibration','NUM':'evaluation','DEU':'evaluation'}
FINAL=str.maketrans('\u05da\u05dd\u05df\u05e3\u05e5','\u05db\u05de\u05e0\u05e4\u05e6')
def letter(c,script):return ud.category(c).startswith('L') and script in ud.name(c,'')
def normalize(surface,language):
 if language in ('Hebrew','Arabic'):
  chars=[]
  for c in surface:
   script=language.upper()
   if (language=='Hebrew' and c=='/') or (language=='Arabic' and c=='\u0640') or (ud.category(c).startswith('M') and script in ud.name(c,'')):continue
   allowed=('\u05d0'<=c<='\u05ea') if language=='Hebrew' else letter(c,'ARABIC')
   if not allowed:raise ValueError('Unsupported character: '+repr(c))
   chars.append(c)
  base=''.join(chars)
  return {'HE_FINAL':base,'HE_FOLDED':base.translate(FINAL)} if language=='Hebrew' else {'AR_LETTERS':base}
 if language not in ('Latin','English'):raise ValueError(language)
 if any(not letter(c,'LATIN') and c not in "'\u2019" for c in surface):raise ValueError('Unsupported Latin-script word: '+repr(surface))
 base=surface.replace("'",'').replace('\u2019','').lower()
 if language=='English':return {'EN_LETTERS':base,'EN_ABJAD':''.join(c for c in base if c not in 'aeiou')}
 expanded=base.replace('\u00e6','ae').replace('\u0153','oe')
 return {'LA_LITERAL':base,'LA_EXPANDED':expanded,'LA_ABJAD':''.join(c for c in expanded if c not in 'aeiou')}
def segment(text,language):
 if language not in ('Arabic','English','Latin'):raise ValueError(language)
 script='ARABIC' if language=='Arabic' else 'LATIN';flags=[]
 for i,c in enumerate(text):
  is_word=letter(c,script)
  if ud.category(c).startswith('L') and not is_word:raise ValueError('Foreign letter: '+repr(c))
  if ud.category(c).startswith('M'):
   if language!='Arabic' or 'ARABIC' not in ud.name(c,''):raise ValueError('Unsupported combining mark: '+repr(c))
   is_word=True
  if language!='Arabic' and c in "'\u2019":is_word=i>0 and i+1<len(text) and letter(text[i-1],script) and letter(text[i+1],script)
  flags.append(is_word)
 spans=[];start=0
 for end in range(1,len(text)+1):
  if end==len(text) or flags[end]!=flags[start]:
   spans.append(dict(start=start,end=end,surface=text[start:end],kind='word' if flags[start] else 'delimiter'));start=end
 return spans
def transform_verse(row):
 language=row['candidate'];flags=[w['source_word_id'] for w in row.get('base_words',[]) if w['morphology_language']!='H'];unknown=[w['source_word_id'] for w in row.get('base_words',[]) if w['morphology_language'] not in ('H','A')]
 if unknown:raise ValueError('Unknown morphology language: '+repr(unknown))
 spans=[dict(kind='word',word_index=i,source_word_id=w['source_word_id'],surface=w['form']) for i,w in enumerate(row['base_words'])] if language=='Hebrew' else segment(row['text'],language)
 tokens=[]
 for s in spans:
  if s['kind']=='word':
   i=len(tokens);tokens.append(dict(token_id=f"{language}|{row['book']}|{row['id']}|{i}",**s,outputs=normalize(s['surface'],language),eligible=not flags,exclusion_reason='mixed_morphology_verse' if flags else None))
 return dict(candidate=language,book=row['book'],verse_id=row['id'],role=ROLES[row['book']],mixed_flag_ids=flags,tokens=tokens,delimiters=[s for s in spans if s['kind']=='delimiter'])
def select_blocks(rows,view,role):
 available=[(t['token_id'],t['outputs'][view]) for r in rows for t in r['tokens'] if t['eligible'] and t['outputs'][view]];required=5000 if role=='fit' else 2000
 if len(available)<required:return dict(pass_gate=False,available=len(available),required=required,blocks=[])
 width=5000 if role=='fit' else 500
 return dict(pass_gate=True,available=len(available),required=required,blocks=[dict(index=i//width,token_ids=[p[0] for p in available[i:i+width]],words=[p[1] for p in available[i:i+width]]) for i in range(0,required,width)])

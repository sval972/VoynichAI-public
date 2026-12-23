"""Known-key table audit helpers; source attribution Greshko (2025), DOI10.1080/01611194.2025.2566408.
Original licensed source remains in LR007 raw files. No repository main/I/O imports execute.
"""
import ast,csv,io,string
from collections import defaultdict
import unicodedata
from pathlib import Path
TABLES=('alpha','beta1','beta2','beta3','gamma1','gamma2')
STATES=('unigram','prefix','suffix')
LETTERS=tuple(string.ascii_lowercase)
ACTIVE=tuple(x for x in LETTERS if x not in 'jkw')
def parse_table(raw):
 rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
 if not rows or rows[0]!=['code','glyphs']:raise ValueError('exact header')
 out=[];seen=set()
 for row in rows[1:]:
  if len(row)!=2 or not all(row):raise ValueError('two nonempty fields')
  code,glyph=row;parts=code.split('_')
  if len(parts)!=3 or parts[0] not in STATES or parts[1] not in TABLES or parts[2] not in LETTERS:raise ValueError('code grammar')
  if code in seen:raise ValueError('duplicate code')
  seen.add(code);out.append(dict(code=code,glyphs=glyph))
 return out
class Rows:
 def __init__(self,rows):self.rows=rows
 def iterrows(self):return enumerate(self.rows)
def source_functions(path,names,globals_extra=None):
 tree=ast.parse(Path(path).read_text(encoding='utf-8-sig'));selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 if set(n.name for n in selected)!=set(names):raise ValueError('function whitelist')
 for n in selected:
  for z in ast.walk(n):
   if isinstance(z,(ast.Import,ast.ImportFrom)) or isinstance(z,ast.Call) and isinstance(z.func,ast.Name) and z.func.id in ('open','eval','exec','compile','__import__'):raise ValueError('I/O or dynamic call')
 env={'MARK_COMPOUND':True,'defaultdict':defaultdict,'unicodedata':unicodedata,'ALPHABET':list(LETTERS),'TABLES':list(TABLES),'STATES':list(STATES)}
 if globals_extra:env.update(globals_extra)
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(path), 'exec'),env)
 return env
def inventory(rows):
 mapping={z['code']:z['glyphs'] for z in rows};reverse={s:defaultdict(set) for s in STATES}
 for z in rows:state,table,letter=z['code'].split('_');reverse[state][z['glyphs']].add(letter)
 codes={s:[(f'{s}_{t}_{l}',l,mapping.get(f'{s}_{t}_{l}',f'{s}_{t}_{l}')) for t in TABLES for l in LETTERS] for s in STATES}
 catalog=defaultdict(list)
 for pc,pl,pg in codes['prefix']:
  for sc,sl,sg in codes['suffix']:catalog[pg+sg].append((pc,sc,pl+sl))
 return mapping,reverse,codes,catalog
def inverse(token,reverse):
 uni=set(reverse['unigram'].get(token,()))
 bi=set()
 for i in range(1,len(token)):
  for a in reverse['prefix'].get(token[:i],()):
   for b in reverse['suffix'].get(token[i:],()):bi.add(a+b)
 return sorted(uni),sorted(bi)
def choices(rows,dec):
 mapping,reverse,codes,catalog=inventory(rows);maps=dec['build_reverse_mappings'](Rows(rows));uni=set(reverse['unigram'])
 unigrams=[];bigrams=[]
 for code,plain,glyph in codes['unigram']:
  u,b=inverse(glyph,reverse);unigrams.append(dict(code=code,plaintext=plain,ciphertext=glyph,active=plain in ACTIVE,mapped=code in mapping,unigram_readings=u,bigram_readings=b,basic=dec['decrypt_naibbe_token'](glyph,*maps,basic=True,compound=False),all_mode=dec['decrypt_naibbe_token'](glyph,*maps,basic=False,compound=False)))
 for pc,pl,pg in codes['prefix']:
  for sc,sl,sg in codes['suffix']:
   glyph=pg+sg;plain=pl+sl;u,b=inverse(glyph,reverse);v1=glyph not in uni;v2=v1 and len(catalog[glyph])==1
   bigrams.append(dict(prefix_code=pc,suffix_code=sc,plaintext=plain,ciphertext=glyph,active=pl in ACTIVE and sl in ACTIVE,mapped=pc in mapping and sc in mapping,raw_catalog_choices=len(catalog[glyph]),unigram_readings=u,bigram_readings=b,v1_accepted=v1,v2_safe=v2,basic=dec['decrypt_naibbe_token'](glyph,*maps,basic=True,compound=False),all_mode=dec['decrypt_naibbe_token'](glyph,*maps,basic=False,compound=False)))
 return unigrams,bigrams

def summarize(rows,unigrams,bigrams):
 mapping,rev,codes,cat=inventory(rows);active_u=[x for x in unigrams if x['active']];active_b=[x for x in bigrams if x['active']];pairs=[]
 for a in ACTIVE:
  for b in ACTIVE:
   group=[x for x in active_b if x['plaintext']==a+b];pairs.append(dict(plaintext=a+b,choices=len(group),v1_accepted=sum(x['v1_accepted'] for x in group),v2_safe=sum(x['v2_safe'] for x in group),different_plaintext_choices=sum(len(set(x['unigram_readings']+x['bigram_readings']))!=1 for x in group)))
 missing=[f'{s}_{t}_{l}' for s in STATES for t in TABLES for l in ACTIVE if f'{s}_{t}_{l}' not in mapping]
 v1=[x for x in active_b if x['v1_accepted']];v2=[x for x in active_b if x['v2_safe']]
 predicates=dict(active_mapping_complete=not missing,active_unigram_unique_and_recovered=all(x['unigram_readings']==[x['plaintext']] and x['basic']==x['plaintext'] for x in active_u),v1_allowed_unique_plaintext=all(set(x['unigram_readings']+x['bigram_readings'])=={x['plaintext']} for x in v1),v2_safe_choice_every_pair=all(x['v2_safe']>0 for x in pairs),decoder_v1_exact=bool(v1) and all(x['basic']==x['plaintext'] for x in v1),decoder_v2_exact=bool(v2) and all(x['basic']==x['plaintext'] for x in v2))
 domains={}
 for name,us,bs in [('canonical23',active_u,active_b),('prototype26',unigrams,bigrams)]:
  domains[name]=dict(unigram_choices=len(us),bigram_choices=len(bs),unigram_mapped=sum(x['mapped'] for x in us),bigram_mapped=sum(x['mapped'] for x in bs),unigram_basic_exact=sum(x['basic']==x['plaintext'] for x in us),bigram_multiple_plaintexts=sum(len(set(x['unigram_readings']+x['bigram_readings']))>1 for x in bs),bigram_unigram_collision=sum(bool(x['unigram_readings']) for x in bs),bigram_raw_alias_or_collision=sum(x['raw_catalog_choices']>1 for x in bs),v1_accepted=sum(x['v1_accepted'] for x in bs),v1_basic_exact=sum(x['v1_accepted'] and x['basic']==x['plaintext'] for x in bs),v2_safe=sum(x['v2_safe'] for x in bs),v2_basic_exact=sum(x['v2_safe'] and x['basic']==x['plaintext'] for x in bs))
 counters=dict(unigrams=[x for x in active_u if x['unigram_readings']!=[x['plaintext']] or x['basic']!=x['plaintext']],v1_ambiguity=[x for x in v1 if set(x['unigram_readings']+x['bigram_readings'])!={x['plaintext']}],v1_decode=[x for x in v1 if x['basic']!=x['plaintext']],v2_decode=[x for x in v2 if x['basic']!=x['plaintext']],v2_unavailable_pairs=[x for x in pairs if not x['v2_safe']])
 overwrites={s:[dict(ciphertext=g,letters=sorted(ls)) for g,ls in sorted(rev[s].items()) if len(ls)>1] for s in STATES}
 return dict(table_rows=len(rows),missing_active_codes=missing,missing_prototype_codes=[f'{s}_{t}_{l}' for s in STATES for t in TABLES for l in LETTERS if f'{s}_{t}_{l}' not in mapping],domains=domains,predicates=predicates,joint_necessary_qualification=all(predicates.values()),per_pair=pairs,counterexamples=counters,reverse_different_letter_overwrites=overwrites)

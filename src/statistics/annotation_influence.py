"""E035 literal comment inventory and descriptive saved-score influence."""
import re,math
from collections import Counter
MODELS=('M2P','GLOBAL','BASE','LINE','MARKER')
def comments(raw):
 return [dict(start=m.start(),end=m.end(),text=m.group(1),raised_mention=bool(re.search(r'\braised\b',m.group(1),re.I))) for m in re.finditer(r'<!([^>]*)>',raw)]
def inventory(records):
 out=[]
 for r in records:
  if r['split']!='train' or r['source_id'] not in ('ZL','IT'):continue
  cc=comments(r['raw_text']);out.append(dict(source=r['source_id'],locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],comments=cc,raised_mention=any(c['raised_mention'] for c in cc)))
 if len({(r['source'],r['locus_id']) for r in out})!=len(out):raise ValueError('Duplicate source locus')
 return out

def summarize(rows):
 folios=[]
 for group in sorted({r['folio_group'] for r in rows}):
  rr=[r for r in rows if r['folio_group']==group];chars=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in MODELS}
  folios.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=chars,bits=bits,bpc={k:v/chars for k,v in bits.items()}))
 n=sum(f['characters'] for f in folios);folds={}
 for i in range(5):
  ff=[f for f in folios if f['fold']==i];folds[str(i)]=dict(folios=len(ff),mean_bpc={k:math.fsum(f['bpc'][k] for f in ff)/len(ff) if ff else None for k in MODELS})
 return dict(tokens=len(rows),characters=n,loci=len({r['locus_id'] for r in rows}),folios=folios,folds=folds,mean_folio_bpc={k:math.fsum(f['bpc'][k] for f in folios)/len(folios) if folios else None for k in MODELS},weighted_bpc={k:math.fsum(f['bits'][k] for f in folios)/n if n else None for k in MODELS})

def audit(rows,flagged):
 marked=[r for r in rows if r['locus_id'] in flagged];kept=[r for r in rows if r['locus_id'] not in flagged]
 def bits(rr):return {k:math.fsum(r['losses'][k]-r['losses']['LINE'] for r in rr) for k in ('BASE','M2P')}
 full=bits(rows);mb=bits(marked);ub=bits(kept)
 return dict(marked_loci=sorted({r['locus_id'] for r in marked}),marked_tokens=len(marked),marked_characters=sum(len(r['token']) for r in marked),marked_affected_events=sum(r['affected'] for r in marked),saved_bits=dict(all=full,marked=mb,unmarked=ub,marked_fraction={k:mb[k]/full[k] if full[k] else None for k in full}),original=summarize(rows),omitting_marked=summarize(kept),lost_folios=sorted({r['folio_group'] for r in rows}-{r['folio_group'] for r in kept}))

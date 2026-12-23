"""Explicit punctuation export view; whole-line exclusion and literal targets retained."""
from src.imaging.qualified_lines import eligibility,ctc_minimum_steps
CORE=tuple([32]+list(range(0x5d0,0x5eb))+[0xfb4f])
ALPHABET32=(None,)+CORE+(39,58)
FORBIDDEN=frozenset('<>[]()/')

def punctuation_eligibility(strings):
 if len(strings)!=1:return dict(eligible=False,reasons=['requires_exactly_one_String'],target=None,codepoints=None)
 target=strings[0]['content'];cps=[ord(c) for c in target];reasons=[]
 if set(target)&FORBIDDEN:reasons.append('editorial_or_fantasy_marker')
 unknown=sorted(set(cps)-set(ALPHABET32[1:]))
 if unknown:reasons.append('outside_declared_punctuation_export_alphabet')
 if not any(0x5d0<=n<=0x5ea or n==0xfb4f for n in cps):reasons.append('no_letter_content')
 return dict(eligible=not reasons,reasons=reasons,target=target,codepoints=cps,unknown_codepoints=[f'U+{n:04X}' for n in unknown])

def qualify_metadata(strings,geometry_ready,box):
 e=punctuation_eligibility(strings)
 if type(geometry_ready) is not bool:raise ValueError('Explicit geometry flag required')
 if not isinstance(box,(list,tuple)) or len(box)!=4 or any(type(n) is not int or not 0<=n<=20000 for n in box) or box[0]>=box[2] or box[1]>=box[3]:raise ValueError('Positive original raster box required')
 width=max(1,round((box[2]-box[0])*32/(box[3]-box[1])));T=(width+1)//2;required=ctc_minimum_steps(e['codepoints']) if e['eligible'] else None;reasons=list(e['reasons'])
 if not geometry_ready:reasons.append('geometry_not_ready')
 if width>1024:reasons.append('width_cap')
 if required is not None and T<required:reasons.append('infeasible_CTC_target')
 return dict(eligibility=e,original_source_box=list(box),resized_width=width,T=T,minimum_steps=required,evaluation_ready=not reasons,reasons=reasons,source_labels_changed=False)

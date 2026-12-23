"""Whole-line export eligibility and leakage-safe source groups, without glyph truth."""

def eligibility(strings):
 reasons=[]
 if len(strings)!=1:return dict(eligible=False,reasons=['requires_exactly_one_String'],target=None,codepoints=None)
 target=strings[0]['content']
 if any(c in '<>[]' for c in target):reasons.append('editorial_delimiter')
 unknown=sorted({ord(c) for c in target if not ('\u05d0'<=c<='\u05ea' or c=='\ufb4f' or c==' ')})
 if unknown:reasons.append('outside_declared_export_alphabet')
 if not any('\u05d0'<=c<='\u05ea' or c=='\ufb4f' for c in target):reasons.append('no_letter_content')
 return dict(eligible=not reasons,reasons=reasons,target=target,codepoints=[ord(c) for c in target],unknown_codepoints=[f'U+{n:04X}' for n in unknown])

def component_assignment(components,count,edges):
 flat=[i for group in components for i in group]
 if len(flat)!=count or set(flat)!=set(range(count)):raise ValueError('components must partition every source line once')
 groups={i:g for g,group in enumerate(components) for i in group}
 for i,j in edges:
  if i not in groups or j not in groups or groups[i]!=groups[j]:raise ValueError('cross-group or invalid overlap edge')
 return groups

def ctc_minimum_steps(target):
 """Feasibility only: one blank is needed between repeated neighboring labels."""
 return len(target)+sum(a==b for a,b in zip(target,target[1:]))

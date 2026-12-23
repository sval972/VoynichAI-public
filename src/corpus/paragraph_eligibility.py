"""E113 structural screen; eligibility is not historical or statistical validity."""
def classify(text,annotation_ids):
 counts={c:text.count(c) for c in '<>[]'}
 reasons=[]
 if counts['<'] or counts['>']:reasons.append('literal_angle')
 if counts['['] or counts[']']:reasons.append('literal_square')
 if annotation_ids:reasons.append('explicit_annotation')
 return dict(characters=len(text),brackets=counts,reasons=reasons,eligible=not reasons)

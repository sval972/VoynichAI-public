import hashlib
IDS=['Gibberish - '+v for v in ['DC_02','DC_07','DC_13','DC_14','DC_17','DC_19','DA_03']]
def view(text):
 if type(text)is not str:raise ValueError('text')
 start=max(0,len(text)-4096);tail=text[start:]
 return dict(start_scalar=start,end_scalar=len(text),tail_scalars=len(tail),tail_UTF8_SHA256=hashlib.sha256(tail.encode('utf8')).hexdigest(),UTF8_tail=tail,omitted_prefix_scalars=start,missing_ID_literal_occurrences=[dict(literal=s,count=text.count(s))for s in IDS],counts_are_lexical_not_execution_or_exclusion=True)

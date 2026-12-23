import hashlib
def view(value):
 if type(value)!=str:raise ValueError('text')
 n=len(value);first=0 if n<=4096 else n-4096;output=[]
 for i,c in enumerate(value):
  if i>=first:output.append(c)
 tail=''.join(output);records=[]
 for suffix in ('DC_02','DC_07','DC_13','DC_14','DC_17','DC_19','DA_03'):
  s='Gibberish - '+suffix;count=0
  for i in range(max(0,n-len(s)+1)):
   if all(value[i+j]==c for j,c in enumerate(s)):count+=1
  records.append({'literal':s,'count':count})
 return {'start_scalar':first,'end_scalar':n,'tail_scalars':len(output),'tail_UTF8_SHA256':hashlib.sha256(tail.encode()).hexdigest(),'UTF8_tail':tail,'omitted_prefix_scalars':first,'missing_ID_literal_occurrences':records,'counts_are_lexical_not_execution_or_exclusion':True}

import itertools,functools
def oracle(a,b):
 @functools.lru_cache(None)
 def solve(i,j):
  if i==len(a):return len(b)-j,1
  if j==len(b):return len(a)-i,1
  ds,cs=solve(i+1,j+1);dd,cd=solve(i+1,j);di,ci=solve(i,j+1)
  values=[(ds+(a[i]!=b[j]),cs),(dd+1,cd),(di+1,ci)];best=min(v[0]for v in values)
  return best,sum(c for d,c in values if d==best)
 d,c=solve(0,0);return d,min(2,c)

def qualify():
 from tools.E984_align_A import compute as A,banded as RA,lcs_length
 from tools.E984_align_B import compute as B,banded as DB,upper_bound
 strings=['']+[''.join(t)for n in range(1,6)for t in itertools.product('ab',repeat=n)];cases=0
 for a in strings:
  for b in strings:
   expected=oracle(a,b);x=A(a,b);y=B(a,b);assert x[:2]==y[:2]==expected,(a,b,expected,x[:2],y[:2]);cases+=1
   for U in [0,expected[0],max(len(a),len(b))]:
    ra=RA(a,b,U);db=DB(a,b,U)
    want=expected if U>=expected[0]else(None,None)
    assert ra[:2]==db[:2]==want,(a,b,U,ra,db,want)
 # Known repeated-character counterexample: trimming a shared prefix loses a tie.
 assert oracle('aa','a')==(1,2)and oracle('a','aa')==(1,2)
 special=[]
 for a,b in [('', ''),('a','b'),('ab','ba'),('é','e\u0301'),('🙂a','a🙂'),('a\r\nb','a\nb'),('\0a','a\0'),('a'*300,'a'*300)]:
  expected=oracle(a,b)if len(a)<20 and len(b)<20 else(0,1)
  assert A(a,b)[:2]==B(a,b)[:2]==expected;special.append(dict(left_scalars=len(a),right_scalars=len(b),distance=expected[0],count_cap2=expected[1]))
 assert A('a'*4097,'b'*4097)[:2]==B('a'*4097,'b'*4097)[:2]==(None,None)
 for a,b in [('abc','abc'),('ab','a'),('abc','XYZQ'),('','abc')]:
  U,ops=upper_bound(a,b);assert U>=oracle(a,b)[0]and lcs_length(a,b)<=min(len(a),len(b))
 return dict(status='PASS',exhaustive_binary_pairs=cases,exact_oracle_count_saturated_only_at_comparison=True,row_antidiagonal_bands_including_too_narrow_checked=True,known_prefix_trim_ambiguity_counterexample=True,special_cases=special,censored4097_mismatch_case=True)

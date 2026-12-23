from fractions import Fraction as F
from math import prod,log2
from hashlib import sha256
def likelihoods(rows,obs):
 counts=tuple(obs.count(i) for i in range(len(rows[0])))
 return tuple(prod((p**n for p,n in zip(row,counts) if n),start=F(1)) for row in rows)
def general_sequence(obs,width):
 alpha=F(1,2);counts=tuple(obs.count(i) for i in range(width));return prod((alpha+j for n in counts for j in range(n)),start=F(1))/prod((width*alpha+j for j in range(len(obs))),start=F(1))
def receipt(p):
 n=p.numerator;d=p.denominator;nb=(n.bit_length()+7)//8;db=(d.bit_length()+7)//8;data=b'VRF1'+nb.to_bytes(8,'big')+n.to_bytes(nb,'big')+db.to_bytes(8,'big')+d.to_bytes(db,'big')
 return dict(encoding='VRF1_unsigned_big_endian_length8_normalized_Fraction',sha256=sha256(data).hexdigest(),numerator_bits=n.bit_length(),denominator_bits=d.bit_length(),display_log2_probability=log2(n)-log2(d) if n else None)
def compare_receipt(actual,expected):
 if actual is None or expected is None:assert actual is None and expected is None;return
 a=dict(actual);b=dict(expected);x=a.pop('display_log2_probability');y=b.pop('display_log2_probability');assert a==b and ((x is None and y is None) or (x is not None and y is not None and abs(x-y)<=1e-8))

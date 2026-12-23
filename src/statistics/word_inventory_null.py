"""Exact moments for binary endpoint-pair counts under whole-word permutations."""
from fractions import Fraction

def _validate(counts,endpoints):
    if len(counts)!=4 or any(type(n) is not int or n<0 for n in counts):raise ValueError('Four nonnegative integer category counts required')
    if endpoints is not None and (len(endpoints)!=2 or any(type(x) is not int or x not in (0,1) for x in endpoints)):raise ValueError('Binary fixed endpoint flags required')

def _fall2(n):return n*(n-1) if n>=2 else 0

def permutation_moments(counts,fixed_endpoints=None):
    _validate(counts,fixed_endpoints);n=sum(counts);A=counts[2]+counts[3];B=counts[1]+counts[3];C=counts[3];S2=A*B-C
    mean=Fraction(S2,n) if n else Fraction(0);second=mean
    if n>=2:
        S3=C*((A-1)*(B-1)-C+1);S4=_fall2(A-C)*_fall2(B)+2*C*(A-C)*_fall2(B-1)+_fall2(C)*_fall2(B-2)
        second+=Fraction(2*S3+S4,n*(n-1))
    if fixed_endpoints is not None:
        a,b=fixed_endpoints
        if n==0:mean=Fraction(a*b);second=mean*mean
        elif n==1:mean=Fraction(a*B+b*A);second=mean*mean
        else:
            edge_mean=Fraction(a*B+b*A,n);mean+=edge_mean;second+=edge_mean+Fraction(2*S2*(a*(B-1)+b*(A-1)+a*b),n*(n-1))
    variance=second-mean*mean
    if variance<0:raise ArithmeticError('Negative exact variance')
    return dict(mean=mean,second_moment=second,variance=variance)

def combine_independent_moments(records):
    mean=sum((r['mean'] for r in records),Fraction(0));variance=sum((r['variance'] for r in records),Fraction(0))
    return dict(mean=mean,variance=variance,second_moment=variance+mean*mean)

def cantelli_reference_bound(mean,variance,threshold,side='upper'):
    if variance<0 or side not in ('upper','lower'):raise ValueError('Valid variance/tail required')
    distance=Fraction(threshold)-mean if side=='upper' else mean-Fraction(threshold)
    return Fraction(1) if distance<=0 else variance/(variance+distance*distance)

def category_score(sequence,fixed_endpoints=None):
    if any(type(c) is not int or c not in range(4) for c in sequence):raise ValueError('Categories00,01,10,11 required')
    _validate([0,0,0,0],fixed_endpoints);s=list(sequence)
    if fixed_endpoints is not None:s=[2*fixed_endpoints[0]]+s+[fixed_endpoints[1]]
    return sum((a//2)*(b%2) for a,b in zip(s,s[1:]))

def encode_moments(record):return {k:dict(numerator=str(v.numerator),denominator=str(v.denominator)) for k,v in record.items()}

def decode_moments(record):return {k:Fraction(int(v['numerator']),int(v['denominator'])) for k,v in record.items()}

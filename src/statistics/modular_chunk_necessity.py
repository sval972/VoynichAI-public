"""Certified finite-field necessity for a constant integer chunk-count map."""
from math import isqrt
def constant_chunk_counts(A,B,prime,should_stop=None):
    if type(prime) is not int or not 2<=prime<=1009 or any(prime%d==0 for d in range(2,isqrt(prime)+1)):raise ValueError('Bounded prime required')
    if not isinstance(A,list) or not A or len(A)>5000 or not isinstance(B,list) or len(B)!=len(A) or not isinstance(A[0],list) or not isinstance(B[0],list):raise ValueError('Paired bounded count matrices required')
    n=len(A[0]);k=len(B[0])
    if not 1<=n<=1024 or k>256 or any(not isinstance(r,list) or len(r)!=n for r in A) or any(not isinstance(r,list) or len(r)!=k for r in B) or any(type(x) is not int or x<0 for r in A+B for x in r):raise ValueError('Nonnegative integer rectangular count matrices required')
    p=prime;basis={}
    for i,(ar,br) in enumerate(zip(A,B,strict=True)):
        if should_stop is not None and should_stop():return dict(status='CENSORED',prime=p,rows_processed=i,certificate=None,modular_solution=None,not_a_decoder_or_integer_feasibility_claim=True)
        a=[x%p for x in ar];b=[x%p for x in br];weights={i:1}
        for pivot,(ba,bb,bw) in sorted(basis.items()):
            factor=a[pivot]
            if not factor:continue
            a=[(x-factor*y)%p for x,y in zip(a,ba)];b=[(x-factor*y)%p for x,y in zip(b,bb)]
            for row,value in bw.items():
                result=(weights.get(row,0)-factor*value)%p
                if result:weights[row]=result
                else:weights.pop(row,None)
        pivot=next((j for j,x in enumerate(a) if x),None)
        if pivot is None:
            column=next((j for j,x in enumerate(b) if x),None)
            if column is not None:return dict(status='MODULAR_RELAXATION_EXCLUDED',prime=p,rows_processed=i+1,certificate=dict(row_coefficients=[[j,c] for j,c in sorted(weights.items())],output_column=column,nonzero_residue=b[column]),modular_solution=None,not_a_decoder_or_integer_feasibility_claim=True)
        else:
            inv=pow(a[pivot],p-2,p);basis[pivot]=([x*inv%p for x in a],[x*inv%p for x in b],{j:c*inv%p for j,c in weights.items()})
    X=[[0]*k for _ in range(n)]
    for pivot,(a,b,weights) in sorted(basis.items(),reverse=True):
        for c in range(k):X[pivot][c]=(b[c]-sum(a[j]*X[j][c] for j in range(pivot+1,n)))%p
    return dict(status='MODULAR_RELAXATION_FEASIBLE',prime=p,rows_processed=len(A),certificate=None,modular_solution=X,not_a_decoder_or_integer_feasibility_claim=True)

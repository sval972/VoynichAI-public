"""Check proof objects and enumerate small assignments, never eliminate rows."""
from itertools import product
def verify(A,B,p,r):
    assert r['prime']==p and r['not_a_decoder_or_integer_feasibility_claim'];m=len(A);n=len(A[0]);k=len(B[0]);status=r['status']
    if status=='MODULAR_RELAXATION_EXCLUDED':
        h=r['certificate'];terms=h['row_coefficients'];assert r['modular_solution'] is None and terms and len({i for i,c in terms})==len(terms) and all(type(i) is int and 0<=i<r['rows_processed']<=m and type(c) is int and 0<c<p for i,c in terms)
        assert all(sum(c*A[i][j] for i,c in terms)%p==0 for j in range(n));column=h['output_column'];assert 0<=column<k;value=sum(c*B[i][column] for i,c in terms)%p;assert value==h['nonzero_residue'] and value!=0
    elif status=='MODULAR_RELAXATION_FEASIBLE':
        X=r['modular_solution'];assert r['certificate'] is None and r['rows_processed']==m and len(X)==n and all(len(row)==k and all(type(x) is int and 0<=x<p for x in row) for row in X)
        assert all(sum(A[i][j]*X[j][c] for j in range(n))%p==B[i][c]%p for i in range(m) for c in range(k))
    elif status=='CENSORED':assert r['certificate'] is r['modular_solution'] is None and 0<=r['rows_processed']<=m
    else:raise AssertionError(status)
def exhaustive(A,B,p):
    n=len(A[0]);k=len(B[0]);checked=0
    for col in range(k):
        found=False
        for assignment in product(range(p),repeat=n):
            checked+=1
            if all(sum(a*x for a,x in zip(row,assignment))%p==B[i][col]%p for i,row in enumerate(A)):found=True;break
        if not found:return False,checked
    return True,checked

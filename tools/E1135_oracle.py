"""Independent metadata scanner and exact Fraction count-mixture oracle."""
from fractions import Fraction as F
from math import factorial,log,prod
def prefix(line):
    assert type(line)==bytes and len(line)<=1048576;b=line[:512];i=1;assert b[0]==123;fields={}
    for key in ('source_index','locus','index','page','group'):
        assert b[i]==34;j=b.index(b'"',i+1);assert b[i+1:j]==key.encode();i=j+1;assert b[i]==58;i+=1
        if key in ('source_index','index'):
            j=i
            while j<len(b) and 48<=b[j]<=57:j+=1
            assert j>i;value=int(b[i:j]);i=j
        else:
            assert b[i]==34;j=b.index(b'"',i+1);part=b[i+1:j];assert part and all(chr(x).isalnum() or x in (46,95) for x in part) and all(x<128 for x in part);value=part.decode('ascii');i=j+1
        fields[key]=value;assert b[i]==44;i+=1
    assert b[i:i+7]==b'"base":' and 1<=fields['index']<=511 and fields['locus'].split('.',1)[0]==fields['page'];return fields
def project_independent(lines,scope,split):
    histories={};source_loci={};locus_sources={}
    for number,line in enumerate(lines):
        e=prefix(line);assert e['group'] in scope['groups'] and e['page'] in scope['pages'] and split[e['group']]['split']=='validation' and e['page'] in split[e['group']]['pages'];identity={k:e[k] for k in ('source_index','locus','page','group')};key=(e['source_index'],e['locus']);assert source_loci.setdefault(e['source_index'],e['locus'])==e['locus'] and locus_sources.setdefault(e['locus'],e['source_index'])==e['source_index'];histories.setdefault(key,[]).append((number,e['index'],identity))
    result=[]
    for key,items in histories.items():
        positions=[a for a,_,_ in items];indices=[a for _,a,_ in items];assert positions==list(range(min(positions),max(positions)+1)) and indices==list(range(1,len(items)+1)) and len(items)>=2 and all(meta==items[0][2] for _,_,meta in items)
        result.append(dict(**items[0][2],word_count=len(items)+1,original_derived_start=min(positions),original_derived_end_exclusive=max(positions)+1,analysis_role='validation'))
    return sorted(result,key=lambda r:(r['source_index'],r['locus']))
def exact_logs(counts,mus):
    xs=[k-3 for k in counts];n=len(xs);s=sum(xs);ind=[];shared=[]
    for mu in mus:
        beta=2/F(mu);p=beta/(beta+1);ind.append(prod((F(x+1)*p*p*(1-p)**x for x in xs),start=F(1)));shared.append(F(factorial(s+1),prod(factorial(x) for x in xs))*beta**2/(beta+n)**(s+2))
    a=sum(ind,F(0))/5;b=sum(shared,F(0))/5
    return dict(independent=log(a.numerator)-log(a.denominator),shared=log(b.numerator)-log(b.denominator),folds=[dict(independent=log(x.numerator)-log(x.denominator),shared=log(y.numerator)-log(y.denominator)) for x,y in zip(ind,shared)])

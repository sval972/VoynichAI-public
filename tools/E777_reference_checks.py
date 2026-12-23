"""Independent character-walk literal checker; no producer imports or regexp."""
ALLOWED={'veritas','veritates','veritatis','veritatem','veritate','veritati','veritatibus'}
def wordchar(c):return c.isalnum() or c=='_'
def reference_signals(text):
    result=[];i=0
    while i<len(text):
        number=text[i:i+2]
        if number not in {'60','64'} or (i and wordchar(text[i-1])):i+=1;continue
        j=i+2;gap=0
        while j<len(text) and text[j] in ' \t' and gap<17:j+=1;gap+=1
        if gap>16:i+=1;continue
        k=j
        while k<len(text) and wordchar(text[k]):k+=1
        word=text[j:k]
        if word.lower() in ALLOWED:
            result.append(dict(number=number,word=word,start=i,end=k,literal=text[i:k]));i=k
        else:i+=1
    return result

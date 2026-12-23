def cases():
    return [dict(identity='AMBIGUOUS',codewords={'a':'0','b':'01','c':'1'},plain_words=['a','b','c','ac']),dict(identity='UNIQUE_NONPREFIX',codewords={'a':'0','b':'01','c':'11'},plain_words=['a','b','c','ab','ba','ac','bba','cab']),dict(identity='UNIQUE_NONPREFIX_NO_SINGLETONS',codewords={'a':'0','b':'01','c':'11'},plain_words=['ab','ba','ac','bba','cab','abc','cba','aa'])]
PRESENTATIONS=[('P00',[0,1,2]),('P01',[11,29,7])]

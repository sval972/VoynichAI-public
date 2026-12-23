"""Start generation depends only on size, count and a public fixed namespace."""
from hashlib import sha256
import random
def starts(k,count,namespace):
    if type(k)is not int or not 2<=k<=256 or type(count)is not int or not 1<=count<=1000 or not isinstance(namespace,str) or not namespace:raise ValueError('bounded literal start contract')
    rng=random.Random(int(sha256(namespace.encode('utf-8')).hexdigest(),16));out=[]
    for _ in range(count):
        key=list(range(k));rng.shuffle(key);out.append(key)
    return out

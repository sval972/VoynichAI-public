"""Oracle neighborhood diagnostic, not a key-recovery algorithm."""
def one_move_neighbors(key,alphabet_size):
    if type(alphabet_size) is not int or alphabet_size<1 or not isinstance(key,(list,tuple)) or not key or len(set(key))!=len(key) or any(type(v) is not int or not 0<=v<alphabet_size for v in key):raise ValueError('Nonempty injective observed key and explicit alphabet size required')
    key=tuple(key);unused=set(range(alphabet_size))-set(key);neighbors=[]
    for i in range(len(key)):
        for value in sorted(unused):new=list(key);new[i]=value;neighbors.append(tuple(new))
        for j in range(i+1,len(key)):new=list(key);new[i],new[j]=new[j],new[i];neighbors.append(tuple(new))
    assert len(set(neighbors))==len(neighbors)==len(key)*(alphabet_size-len(key))+len(key)*(len(key)-1)//2
    return sorted(neighbors)

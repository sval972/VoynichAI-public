"""Direct Unicode/adjacency reconstruction; no producer design import."""
import itertools,unicodedata

def reconstruct(source,prefix_indices):
    eligible={};seen=set();adjacency={}
    for index,word in enumerate(source):
        groups=[]
        for char in word:
            if unicodedata.category(char).startswith('M') and groups and not unicodedata.category(groups[-1][0]).startswith('M'):groups[-1]+=char
            else:groups.append(char)
        if word in seen or not 2<=len(groups)<=3 or not all(unicodedata.category(u[0]).startswith('L') for u in groups):continue
        seen.add(word);eligible[index]=dict(index=index,literal_word=word,units=groups,letter_leading=True)
        for unit in groups:adjacency.setdefault(unit,set()).add(index)
    chosen=[30];frontier=set()
    for unit in eligible[30]['units']:frontier.update(adjacency[unit])
    while len(chosen)<16:
        remaining=frontier-set(chosen);assert remaining,'Registered fixed seed cannot reach sixteen'
        index=min(remaining);chosen.append(index)
        for unit in eligible[index]['units']:frontier.update(adjacency[unit])
    assert chosen[:4]==prefix_indices;selection=[eligible[i] for i in chosen];labels=sorted({u for row in selection for u in row['units']});assert len(labels)<=32;words=[[labels.index(u) for u in row['units']] for row in selection]
    # Closed form of the fixed31leaf subtree: split the first15 depth4leaves,
    # retaining the last depth4leaf. This does not reuse producer splitting code.
    sub=[format(i,'04b')+bit for i in range(15) for bit in ['0','1']]+['1111'];suffix=['0']+[('1'+leaf)[::-1] for leaf in sorted(sub)];assert len(set(suffix))==32 and all(not b.endswith(a) for a in suffix for b in suffix if a!=b)
    domain=sorted((''.join(bits) for n in range(1,9) for bits in itertools.product('01',repeat=n)),key=lambda s:(len(s),s));ambiguous=['0','01','1']+[s for s in domain if s not in ['0','01','1']][:29];assert ambiguous[0]+ambiguous[2]==ambiguous[1]
    codebooks=dict(SUFFIX=suffix,AMBIGUOUS=ambiguous);models=[];truth=[]
    for level in [4,8,16]:
        for encoder in ['SUFFIX','AMBIGUOUS']:
            codes=codebooks[encoder];images=[''.join(codes[u] for u in word) for word in words];raws=sorted(set(images[:level]));name=encoder+'_n'+str(level).zfill(2);models.append(dict(model_name=name,encoder=encoder,level=level,is_negative=False,plaintext_words=words,observed_occurrences=raws+raws[:1],unit_inventory=list(range(32)),atom_alphabet=['0','1'],max_codeword_length=8));truth.append(dict(model_name=name,actual_key=[[u,codes[u]] for u in range(32)],all_word_images=images,generating_word_indices_by_raw={raw:[i for i,value in enumerate(images[:level]) if value==raw] for raw in raws},actual_code_compatible_word_indices_by_raw={raw:[i for i,value in enumerate(images) if value==raw] for raw in raws}))
    for model in [m for m in models if m['level']==16]:
        item=dict(model);item['model_name']=model['model_name']+'_ONE_ATOM_NEGATIVE';item['is_negative']=True;raws=sorted(set(model['observed_occurrences'])|{'0'});item['observed_occurrences']=raws+raws[:1];models.append(item)
    return dict(selection=selection,unit_labels=labels,unit_words=words,models=models,truth=truth,codebooks=codebooks)

def query_identities(models):
    identities=[]
    for m in models:
        if m['is_negative']:continue
        identities.append((m['model_name'],'BASE',None));raws=sorted(set(m['observed_occurrences']))
        identities.extend((m['model_name'],'MARGINAL',(ri,wi)) for ri in range(len(raws)) for wi in range(16))
    identities.extend((m['model_name'],'NEGATIVE_BASE',None) for m in models if m['is_negative'])
    for m in models:
        if m['is_negative'] or m['level']!=16:continue
        for kind in ['DIFFERENT_TYPES','REPEATED_TYPE']:
            if kind=='DIFFERENT_TYPES' and len(set(m['observed_occurrences']))<2:continue
            identities.extend((m['model_name'],kind,(i,j)) for i,j in itertools.product(range(16),repeat=2))
    return identities

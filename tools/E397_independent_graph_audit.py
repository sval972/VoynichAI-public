"""Independent point-set full-rendering and graph audit; no producer imports."""
from tools.E396_bounded_rendering_oracle import oracle,decision
def audit(d,points,key,gaps,budget,route_cap):
    raw=set(map(tuple,points))
    if raw:
        ox=min(x for x,y in raw);oy=min(y for x,y in raw);obs={(x-ox,y-oy) for x,y in raw};w=max(x for x,y in obs)+1;h=max(y for x,y in obs)+1;origin=[ox,oy]
    else:obs=set();w=h=0;origin=[0,0]
    assert d['origin']==origin and d['size']==[w,h] and d['pixel_error_budget']==budget and d['allowed_gaps']==gaps;cs=[];shapes={};maxh=h
    for label,part in sorted(key.items()):
        x0=min(x for x,y in part);y0=min(y for x,y in part);part={(x-x0,y-y0) for x,y in part};tw=max(x for x,y in part)+1;th=max(y for x,y in part)+1;maxh=max(maxh,th);shapes[label]=part
        for x in range(w-tw+1):
            layer={(px+x,y) for px,y in part};extra=len(layer-obs)
            if extra<=budget:cs.append(dict(id=len(cs),label=label,start=x,end=x+tw,size=[tw,th],bits_hex=hex(sum(1<<(y*w+px) for px,y in layer)),unobserved_layer_pixels=extra))
    assert d['candidates']==cs and d['canvas_height']==maxh;ss=d['states'];assert ss[0]==dict(id=0,end=0,covered_bits_hex='0x0') and [s['id'] for s in ss]==list(range(len(ss)));reach={0}
    for a,b,ci,gap in sorted(d['edges'],key=lambda e:ss[e[0]]['end']):
        assert a in reach;reach.add(b);c=cs[ci];assert ss[b]['end']==c['end']>ss[a]['end'];assert c['start']==0 and gap is None if a==0 else gap in gaps and c['start']==ss[a]['end']+gap;assert int(ss[b]['covered_bits_hex'],16)==int(ss[a]['covered_bits_hex'],16)|int(c['bits_hex'],16)
    assert reach==set(range(len(ss)));bits=sum(1<<(y*w+x) for x,y in obs);costs={s['id']:(int(s['covered_bits_hex'],16)^bits).bit_count() for s in ss if s['end']==w};term=sorted(i for i,c in costs.items() if c<=budget);assert d['terminal_state_ids']==term and d['terminal_costs']=={str(i):costs[i] for i in term};counts=[0]*len(ss)
    for sid in sorted(range(len(ss)),key=lambda i:ss[i]['end'],reverse=True):counts[sid]=int(sid in term)+sum(counts[b] for a,b,ci,g in d['edges'] if a==sid)
    assert counts==d['suffix_route_counts'] and counts[0]==d['proven_rendering_count_lower_bound'];records=[];rendered_units=[]
    for path,cost in zip(d['retained_routes'],d['retained_route_costs']):
        node=0;layers=[];units=[]
        for ei in path:
            a,b,ci,g=d['edges'][ei];assert a==node;node=b;c=cs[ci];layers.append([c[k] for k in ['label','start','end']]);units.append(dict(label=c['label'],points=sorted([[x+c['start'],y] for x,y in shapes[c['label']]])))
        assert node in term and cost==costs[node];records.append(dict(layers=layers,error=cost));rendered_units.append(units)
    assert len(records)==len(d['retained_routes'])==len(d['retained_route_costs']) and len({str(r) for r in records})==len(records);expected=oracle(points,key,gaps,budget);assert all(r in expected for r in records)
    if d['graph_construction_complete']:assert d['exact_rendering_count']==counts[0]==len(expected) and len(records)==min(route_cap,len(expected))
    else:assert d['exact_rendering_count'] is None and counts[0]<=len(expected)
    if d['status']=='COMPLETE':assert sorted(records,key=lambda r:r['layers'])==expected and all(d[k]==v for k,v in decision(expected).items()) and d['retained_sequences_exhaustive']
    else:assert d['refused'] and d['supported_sequence'] is None and d['reason']=='CENSORED' and not d['retained_sequences_exhaustive']
    return dict(states=len(ss),placements=len(cs),renderings=len(expected),rendered_units=rendered_units)

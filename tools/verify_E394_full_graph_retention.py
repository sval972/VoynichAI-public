from pathlib import Path
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E394_rendering_oracle import shapes
reg=load('data/metadata/E394_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E394_retention_replay_freeze.json')['bindings']);check_guard('E394_full_graph_retention_replay_v1');start=time.perf_counter();R=Path('results/E394/v1');keyshapes=shapes();count=0;states=0;placements=0
with gzip.open(R/'all_full_graphs.jsonl.gz','rt',encoding='utf8') as full,(R/'all_cases.jsonl').open(encoding='utf8') as compact:
    for line in full:
        f=json.loads(line);c=json.loads(next(compact));assert all(f[k]==c[k] for k in ['mask','key','gap_law']);d=f['graph'];result=c['result'];mask=f['mask'];pts={(i%4,i//4) for i in range(8) if mask&(1<<i)}
        if pts:
            ox=min(x for x,y in pts);oy=min(y for x,y in pts);pts={(x-ox,y-oy) for x,y in pts};w=max(x for x,y in pts)+1;h=max(y for x,y in pts)+1;origin=[ox,oy]
        else:w=h=0;origin=[0,0]
        assert d['size']==[w,h] and d['origin']==origin and d['graph_construction_complete'];expected=[]
        for k,part in [('a',keyshapes[f['key'][0]]),('b',keyshapes[f['key'][1]])]:
            hh=max(y for x,y in part)+1
            if hh>h:continue
            for x in range(w-1):
                layer={(px+x,y) for px,y in part}
                if layer<=pts:expected.append(dict(id=len(expected),label=k,start=x,end=x+2,size=[2,hh],bits_hex=hex(sum(1<<(y*w+px) for px,y in layer))))
        assert d['candidates']==expected;ss=d['states'];assert ss[0]==dict(id=0,end=0,covered_bits_hex='0x0') and [s['id'] for s in ss]==list(range(len(ss))) and len({(s['end'],s['covered_bits_hex']) for s in ss})==len(ss);reachable={0}
        for a,b,ci,gap in sorted(d['edges'],key=lambda e:ss[e[0]]['end']):
            assert a in reachable;reachable.add(b);candidate=expected[ci];aa=ss[a];bb=ss[b];assert bb['end']==candidate['end']>aa['end'] and (candidate['start']==0 and gap is None if a==0 else gap in reg['gap_laws'][f['gap_law']] and candidate['start']==aa['end']+gap);assert int(bb['covered_bits_hex'],16)==int(aa['covered_bits_hex'],16)|int(candidate['bits_hex'],16)
        assert reachable==set(range(len(ss)));bits=sum(1<<(y*w+x) for x,y in pts);term=[s['id'] for s in ss if s['end']==w and int(s['covered_bits_hex'],16)==bits];assert d['terminal_state_ids']==term;counts=[0]*len(ss)
        for sid in sorted(range(len(ss)),key=lambda i:ss[i]['end'],reverse=True):counts[sid]=int(sid in term)+sum(counts[b] for a,b,ci,g in d['edges'] if a==sid)
        assert counts==d['suffix_route_counts'] and counts[0]==d['exact_rendering_count']==result['exact_rendering_count'];paths=sorted([[[expected[d['edges'][ei][2]][k] for k in ['label','start','end']] for ei in path] for path in d['retained_routes']]);assert paths==result['renderings'];assert all(d[k]==result[k] for k in ['status','retained_sequences','supported_sequence','refused','reason','retained_sequences_exhaustive']);count+=1;states+=len(ss);placements+=len(expected)
        if count%2048==0:dump(R/'retention_independent_checkpoint.json',dict(cases=count,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
    assert not compact.read()
assert count==49152;dump(R/'full_graph_retention_validation.json',dict(status='pass',cases=count,states=states,admissible_placements=placements,all_full_graphs_match_original_complete_renderings=True,all_candidates_membership_transitions_suffix_counts_checked=True,no_production_decoder_import=True,seconds=time.perf_counter()-start));print(dict(status='pass',cases=count,states=states,placements=placements,seconds=time.perf_counter()-start))

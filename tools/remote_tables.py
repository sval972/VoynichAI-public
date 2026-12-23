"""Tabulate audited aggregate receipts. No manuscript inputs or fitting."""
from pathlib import Path
from statistics import median
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import remote_cases as c

def table(dev):
    keys=c.DEV if dev else c.SYN+c.EXT
    pin=c.pins()
    results={k:c.load(k,pin) for k in keys}
    out=['# E2413 | '+('Development' if dev else 'Independent draws and exposed practice texts'),
         '', '[Rules](../../experiments/E2413_MODEL.md). All log scores are mean bits per eligible token within a sheet, then averaged over contributing sheets. Higher is better. Net compares added with disrupted. The range resamples sheets at fixed fits. Worst drops one evaluation sheet. Diagnostics on first appearances and the subset with no near antecedent use the same fits. Each case links to the per-sheet sums, every omission, component weights and support.','']
    def row(*items):
        out.append('|'+'|'.join(f'{x:.7f}' if type(x)==float else str(x) for x in items)+'|')
    def header(text):
        x=text.split('/')
        row(*x)
        row(*(['---']*len(x)))
    if not dev:
        out+=['The target is at least 8/10 detections and at most 1/10 on each null. Parentheses give 95% Wilson limits. Both masks use the same underlying construction. The third column of counts requires both to pass together.','']
        header('Arm/IT/ZL/Both')
        for arm in c.ARMS:
            counts=[]
            for views in (['IT'],['ZL'],c.READ):
                n=sum(all(results[f'{arm}-{v}-{i}']['screen'] for v in views) for i in range(10))
                a,b=c.other.interval(10,n)
                counts.append(f'{n}/10 ({a:.3f}–{b:.3f})')
            row(arm,*counts)
            print(out[-1])
        out.append('')
    header('Case/Positions/Sheets/Base/Added/Disrupted/Gain/Net/First/Non-near/Worst/Low/High/Pass')
    for k in keys:
        r=results[k]
        a=r['summary']
        v=a['all']
        row(f'[{k}]({k}.json)',v['n'],v['sheets'],*(v[t] for t in ('base','added','disrupted','gain','net')),
            *(a.get(t,{}).get('gain','—') for t in ('first','distant')),min(r['drop'].values()),*r['interval'],r['screen'])
        if k not in c.SYN:
            print(out[-1])
    out+=['','Fitting types sum across the five overlapping fits. References count distinct anchors once per event. Changed pool compares the normalized side weights, including changes with zero probability on a particular answer. The last column counts numerical differences in the exact and disrupted component log scores for the observed outcome, without applying any screen to that count.','']
    header('Case/Types/Movable/Changed/References/Known/Supported/Movable refs/Changed refs/Changed pool refs/Events with changed pool/Changed term')
    for k in keys:
        r=results[k]
        row(k,*map(sum,zip(*(v['key_counts'] for v in r['fits'].values()))),*(r['exposure'][t] for t in
              ('references','known','supported','movable','changed','changed_pool','event_changed_pool','event_score_changed_component')))
        if k not in c.SYN:
            print(out[-1])
    if dev:
        out+=['','## Overlapping summaries','',
        'First and seen partition the opportunities. Distant is a subset of first. Related is its complement over all events, including exact returns. Each subset uses equal weighting of the sheets represented in that subset. The pooled ratio weights positions equally instead.','']
        header('View/Population/Events/Sheets/Gain/Net/Pooled gain')
        for k,r in results.items():
            for t,v in r['summary'].items():
                row(k,t,v['n'],v['sheets'],v['gain'],v['net'],sum(x['gain'] for x in r['bins'][t].values())/v['n'])
                print(out[-1])
        out+=['','## Omission influence','','Loss is the full mean minus the remaining mean after dropping this sheet without refitting.','']
        header('View/Sheet/Events/Sheet gain/Mean after omission/Loss')
        for k,r in results.items():
            for h,v in r['bins']['all'].items():
                row(k,h,v['n'],v['gain']/v['n'],r['drop'][h],r['summary']['all']['gain']-r['drop'][h])
    out+=['',f'{len(keys)} verified receipts. {sum(r["cpu"] for r in results.values()):.1f} summed case CPU seconds through aggregation, excluding the separate replay.']
    print(out[-1])
    raw=('\n'.join(out)+'\n').encode()
    filename=c.OUT/('development.md' if dev else 'controls.md')
    if filename.exists():
        assert filename.read_bytes()==raw
    else:
        with filename.open('xb') as f:
            f.write(raw)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['development'],['controls'])
    table(sys.argv[1]=='development')

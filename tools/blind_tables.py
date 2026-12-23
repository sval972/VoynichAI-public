"""Format the frozen invented receipts, without invoking placement or reading any image."""
import json
from pathlib import Path
from hashlib import sha256
P=Path(__file__).resolve().parents[1]/'reports/blind_location'
def output():
    out=['# Invented challenge | Full denominators','',
        'Each condition has 100 independent source rows with two edits apiece. Row shows correct identifications out of 200. Correct requires both endpoints and the right row. A wrong call includes a confident position on the wrong row. Errors are signed (predicted minus true) and absolute mean separation errors in pixels among calls.','',
        '|Condition|Method|Row|Seams|Correct|Wrong|Refused|Wrong/all|Wrong/called|Mean error|Mean absolute|',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    q=['','## Query comparison','',
       'Strict wins count unresolved and tied cases as failures. The distractor has no true change. For it W means a larger predicted value on the rendering with added interference. Mid gives ties and refusals half. Bounds put refusals at zero and one. All figures after the counts are proportions.','',
       '|Condition|Method|W|Tie|Loss|Unresolved|Mid|Worst|Best|',
       '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    ci=['','## Paired row uncertainty','',
        'Point estimate and descriptive 95% bootstrap intervals with the two renderings always resampled together. Constant outcomes give degenerate resamples. No certainty outside this draw follows. The remaining intervals and outputs are in the linked receipts.','',
        '|Condition|Method|Row recovery|Seam recovery|Wrong/called|Strict wins|Mid|',
        '|---|---|---:|---:|---:|---:|---:|']
    for name in ('clean','ordinary','repeated','contact','damage','distractor'):
        for method in ('shape','linear'):
            path='challenge/'+name+'.json'
            d=json.loads((P/path).read_bytes())['summary'][method]
            c=d['totals']
            m=d['metrics']
            assert c['correct']+c['wrong']+c['abstain']==c['seams']
            assert c['wins']+c['ties']+c['losses']+c['unresolved']==100
            assert c['images']==200
            prefix=f'|[{name}]({path})|{method}|'
            def counts(fields):return ''.join(str(c[k])+'|' for k in fields.split())
            def values(fields):return ''.join(f'{m[k][0]:.4f}|' for k in fields.split())
            out.append(prefix+counts('rows seams correct wrong abstain')+values('wrong_all wrong_calls signed_error abs_error'))
            q.append(prefix+counts('wins ties losses unresolved')+values('mid low high'))
            ci.append(prefix+''.join('%.4f [%.4f, %.4f]|'%tuple(m[k]) for k in ['row','recovery','wrong_calls','order','mid']))
    return '\n'.join(out+q+ci)+'\n'
if __name__=='__main__':
    print(output(),end='')

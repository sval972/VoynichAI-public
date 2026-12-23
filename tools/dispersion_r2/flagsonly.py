"""Child-only realized-score adapter. No numeric result crosses this boundary."""
import json
import pair
from output import validate,canonical,NAMES


def run(read,objects,spec,sizes,deny,reference,limits):
    data = pair.run(read,objects,spec,sizes,deny,reference)
    checked = json.loads(pair.release(data,limits))
    release = {k:{a:checked[k][a] for a in NAMES} for k in ('ZL','IT')}
    release['shared'] = {a:checked['shared'][a.removeprefix('reject_')] for a in NAMES}
    return validate(canonical(release),'flags',limits)

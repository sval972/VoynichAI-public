from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E813_io as io
from tools.E813_pixels import extract,bounded_json
from tools.E813_model import foreground,analyze

def main():
    io.verify();reg=io.read('data/metadata/E813_preregistration.json');old=io.read('results/E812/v1/observations/13_observation.json');figures=old['figures'];assert len(figures)==6 and [x['slot'] for x in figures]==list(range(1,7)) and reg['thresholds']==[128,64,192]
    folder=io.local(io.BASE+'/source');folder.mkdir(exist_ok=False)
    try:rasters=extract(io.local(reg['source_image_path']),[x['whole'] for x in figures],old['pixels'])
    except (ValueError,OSError) as e:
        bounded_json(folder/'stop.json',dict(utc=io.now(),status='NOT_READY',reason=str(e),source_image_sha256=reg['source_image_sha256'],image_open_attempts=1,source_views=0),folder);print(json.dumps(dict(status='NOT_READY',reason=str(e))));return
    bounded_json(folder/'selected_rasters.json',dict(utc=io.now(),source_path=reg['source_image_path'],source_sha256=reg['source_image_sha256'],**rasters),folder)
    rows=[]
    for t in reg['thresholds']:
        for f,r in zip(figures,rasters['rasters']):
            points=foreground(r,t);out=analyze(points,f['whole'],f['body_hint'],f['affix_hint']);passed=out['status']=='MEASURED' and out['complete_ownership'] and out['slot']==f['slot']
            rows.append(dict(source_slot=f['slot'],threshold=t,output=out,complete_pass=passed))
    gates={str(t):all(r['complete_pass'] for r in rows if r['threshold']==t) for t in reg['thresholds']}
    bounded_json(folder/'measurements.json',dict(utc=io.now(),rows=rows,condition_gates=gates,source_views=0,full_PNG_decodes=1,selected_condition_analyses=18,no_retuning=True),folder)
    print(json.dumps(dict(rows=len(rows),gates=gates,full_PNG_decodes=1,source_views=0)))

if __name__=='__main__':main()

"""Local-only historical CLIP control. Never distributes photographs."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image


def opaque(*parts):
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:20]


def save_json(path, obj):
    data=(json.dumps(obj,indent=2,sort_keys=True)+"\n").encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        assert path.read_bytes()==data
    else:
        path.write_bytes(data)


def mask(recipe, work):
    local=work/"blind"
    local.mkdir(exist_ok=True)
    prompts={"scene":{},"writing":{}}
    keys={}
    hashes={}
    for row in recipe["cases"]:
        photo=opaque("image",row["case"])
        raw=(work/row["file"]).read_bytes()
        with Image.open(work/row["file"]) as im:
            tile=im.convert("RGB").crop(tuple(row["crop"]))
        square=Image.new("RGB",(max(tile.size),)*2,(127,127,127))
        square.paste(tile,((square.width-tile.width)//2,(square.height-tile.height)//2))
        dst=local/(photo+".png")
        square.resize((224,224),Image.Resampling.BICUBIC).save(dst)
        hashes[photo]={"source":hashlib.sha256(raw).hexdigest(),"masked":hashlib.sha256(dst.read_bytes()).hexdigest()}
        keys[photo]={"case":row["case"],"use":row["use"]}
        for phase in prompts:
            h=opaque(phase,row["case"])
            prompts[phase][h]=row[phase]
            keys[photo][phase]=h
    save_json(local/"prompts.json",prompts)
    save_json(work/"keys.json",keys)
    save_json(work/"image_digests.json",hashes)


def infer(local, runtime, models):
    sys.path.insert(0,str(runtime.resolve()))
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    opts.inter_op_num_threads=1
    def session(name):
        return ort.InferenceSession(str(models/name),sess_options=opts,providers=["CPUExecutionProvider"])
    vis=session("vision_model_quantized.onnx")
    txt=session("text_model_quantized.onnx")
    tokenizer=Tokenizer.from_file(str(models/"tokenizer.json"))
    config=json.loads((models/"preprocessor_config.json").read_bytes())
    prompts=json.loads((local/"prompts.json").read_bytes())
    def normalized(session,feed):
        v=session.run(None,feed)[0][0]
        return v/np.linalg.norm(v)
    vectors={}
    for phase,items in prompts.items():
        vectors[phase]={}
        for handle,phrase in items.items():
            ids=tokenizer.encode(phrase).ids
            assert len(ids)<=77
            vectors[phase][handle]=normalized(txt,{"input_ids":np.asarray([ids],dtype=np.int64)})
    scores={}
    for path in sorted(local.glob("*.png")):
        with Image.open(path) as im:
            assert im.size==(224,224) and im.mode=="RGB"
            pixels=np.asarray(im,dtype=np.float32)*config["rescale_factor"]
        pixels=(pixels-np.asarray(config["image_mean"],dtype=np.float32))/np.asarray(config["image_std"],dtype=np.float32)
        v=normalized(vis,{"pixel_values":pixels.transpose(2,0,1)[None]})
        scores[path.stem]={phase:{h:round(float(v@x),8) for h,x in group.items()} for phase,group in vectors.items()}
    return scores


def choose(scores):
    ordered=sorted(scores,key=scores.get,reverse=True)
    return ordered[0] if scores[ordered[0]]>=.20 and scores[ordered[0]]-scores[ordered[1]]>=.025 else None


def grade(scores,keys):
    answer={}
    for photo,phases in scores.items():
        key=keys[photo]
        out={"use":key["use"]}
        for phase,values in phases.items():
            correct=key[phase]
            full=choose(values)
            absent=choose({h:v for h,v in values.items() if h!=correct})
            out[phase]={"present":"abstain" if full is None else "correct" if full==correct else "wrong",
                        "absent":"abstain" if absent is None else "wrong"}
        answer[key["case"]]=out
    return answer


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=["mask","infer","grade"])
    p.add_argument("--work",type=Path,default=Path("tmp/bath_pilot"))
    p.add_argument("--results",type=Path,default=Path("results/feasibility/bath_20261130"))
    args=p.parse_args()
    if args.stage=="mask":
        mask(json.loads((args.results/"recipe.json").read_bytes()),args.work)
    elif args.stage=="infer":
        save_json(args.results/"scores.json",infer(args.work/"blind",args.work/"runtime",args.work))
    else:
        save_json(args.results/"grade.json",grade(json.loads((args.results/"scores.json").read_bytes()),
                  json.loads((args.work/"keys.json").read_bytes())))

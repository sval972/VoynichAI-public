"""A fresh app-server turn receives an invented PNG inline, with no attachment path."""
import base64
from collections import Counter
import json
from queue import Queue,Empty
import subprocess
from threading import Thread
from time import monotonic
from tools.phase1_reader_direct_canary import CLI,CFG,FLAGS,NEUTRAL,OUT,QUERY,hashed,store


def main():
    raw=(OUT/"k39.png").read_bytes()
    url="data:image/png;base64,"+base64.b64encode(raw).decode()
    proc=subprocess.Popen([CLI,"app-server",*CFG,*FLAGS,"--stdio"],cwd=NEUTRAL,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding="utf8")
    queue=Queue()
    def reader():
        for line in proc.stdout:queue.put(json.loads(line))
        queue.put(None)
    Thread(target=reader,daemon=True).start()
    def send(record):
        proc.stdin.write(json.dumps(record)+"\n");proc.stdin.flush()
    types=Counter();answer=[];meta=dict(image=hashed(raw),transport="inline image data URL",cwd=str(NEUTRAL))
    def wait(until):
        stop=monotonic()+100
        while monotonic()<stop:
            r=queue.get(timeout=max(.05,stop-monotonic()))
            if r is None:raise RuntimeError("connection ended")
            method=r.get("method","")
            if method=="item/completed":
                item=r["params"]["item"];types[item["type"]]+=1
                if item["type"]=="agentMessage":answer.append(item["text"])
            if "id" in r and "method" in r:
                raise RuntimeError("unexpected server request: "+method)
            if until(r):
                if "error" in r:raise RuntimeError("server refused: "+r["error"].get("message","")[:220])
                return r
        raise TimeoutError()
    def request(i,m,p):
        send(dict(id=i,method=m,params=p));return wait(lambda r:r.get("id")==i)["result"]
    try:
        request(1,"initialize",dict(clientInfo=dict(name="image_check",title="Image check",version="1")))
        send(dict(method="initialized"))
        conf=request(2,"thread/start",dict(cwd=str(NEUTRAL),ephemeral=True,approvalPolicy="never",sandbox="read-only"))
        meta.update(start_response_fields=sorted(conf),model=conf.get("model"),provider=conf.get("modelProvider"),
             instruction_sources_count=len(conf.get("instructionSources") or []),
             reported_project_instruction=any("voynich" in json.dumps(x).lower() for x in conf.get("instructionSources",[])),
             executed_tools_inventory="tools" in conf,actual_sandbox=conf.get("sandbox"))
        tid=conf["thread"]["id"]
        request(3,"turn/start",dict(threadId=tid,input=[dict(type="text",text=QUERY),dict(type="image",url=url)]))
        last=wait(lambda r:r.get("method")=="turn/completed")["params"]["turn"]
        meta.update(status=last["status"],turn_fields=sorted(last),item_types=dict(types),answer=answer)
    except (RuntimeError,TimeoutError,Empty) as e:meta["error"]=str(e)
    finally:
        proc.stdin.close()
        try:proc.wait(timeout=8)
        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=8)
    store(OUT/"inline.json",meta);print(meta)


if __name__=="__main__":main()

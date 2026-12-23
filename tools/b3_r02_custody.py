"""Seal each call together with the exact model limits presented on that offer."""
from tools.phase1_b3_custody import PANELS, arms, handle, issue, secret, selected_bank, store
from tools.phase1_b3_offers import train


def score(rows, profiles, directory, *, practice):
    directory.mkdir(parents=True,exist_ok=True)
    key=secret(directory)
    models, calls, joins = {}, {}, {}
    for r in rows:
        if r["stage"]!="challenge":
            continue
        source=profiles[r["sig"]]
        for arm, roster in arms(r["family"],r["index"],r["work"]).items():
            for w in ("IT","ZL"):
                for panel, domain in PANELS.items():
                    for version in ("joint","original"):
                        for method in ("fixed","fitted"):
                            model_key=(roster,w,panel,version,method)
                            if model_key not in models:
                                bank,cal=selected_bank(rows,profiles,method,roster,w,version)
                                models[model_key]=bank,train(bank,cal,w,domain)
                            bank,model=models[model_key]
                            ident=handle(key,r["work"],r["family"],r["index"],arm,w,panel,version,method)
                            assert ident not in calls
                            query=source["profiles"][w][version] if source else None
                            call,bridge=issue(query,bank,model,w,panel,key,ident)
                            if "fault" in model:
                                call["model_limits"]=dict(fault=model["fault"])
                            else:
                                call["model_limits"]=dict(margin=model["margin"],bands={
                                    h:model["bands"][family] for h,family in bridge["candidates"].items()})
                            calls[ident]=call
                            joins[ident]=dict(**bridge,work=r["work"],truth=r["family"],index=r["index"],
                                truth_setting=r["s"],book=source["book"] if source else None,
                                arm=arm,witness=w,panel=panel,version=version,method=method)
    assert len(models)==112 and len(calls)==6080
    return dict(calls=store(directory/"calls.json",calls),bridge=store(directory/"bridge.json",joins),
                rows=len(calls),practice=practice)

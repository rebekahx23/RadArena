import json,sys
sys.path.insert(0,"/Users/rebekahxing/Documents/ChatGPT/CS329Z RadArena/runs/_scratch/sf_lib")
from sfcommon import parse_json
S=json.load(open("runs/_scratch/sf-p1-capability-20261206/sets.json"))
def load(path,p1=False):
    out={}
    for l in open(path):
        r=json.loads(l);k=r["key"].split("|")
        if p1: task,uid,cond=k
        else: _,task,uid,cond=k
        out[(task,uid,cond)]=(parse_json(r["text"]) or {}).get("answer")
    return out
srcs={"v0":load("runs/_scratch/sf-p1-capability-20261206/rows-google__gemini-3-flash-preview.jsonl",True)}
import os
for v in ["v1_native_orig","v1r_repeat","v2_crops","v3_crops_clahe","v4_tiles"]:
    srcs[v]=load(f"runs/_scratch/sf-p8-resolution-20261206/{v}/rows-google__gemini-3-flash-preview.jsonl")
srcs["g35_v0"]=load("runs/_scratch/sf-p1-capability-20261206/rows-google__gemini-3.5-flash.jsonl",True)
p35="runs/_scratch/sf-p8-resolution-20261206/v1_native_orig/rows-google__gemini-3.5-flash.jsonl"
if os.path.exists(p35): srcs["g35_v1"]=load(p35)
for v,d in srcs.items():
    # ptx: per image answer (true cond = own image; decoy cond = decoy image)
    img={}
    for it in S["ptx"]:
        for cond,fn,lab in [("true",it["frontal"],it["label"]),("decoy",it["decoy_frontal"],"yes" if it["label"]=="no" else "no")]:
            img.setdefault(fn,[]).append((d.get(("ptx",it["uid"],cond)),lab))
    pos=[a for x in img.values() for a,l in x if l=="yes"]; neg=[a for x in img.values() for a,l in x if l=="no"]
    n_pos=sum(1 for it in S["ptx"] if it["label"]=="yes" and d.get(("ptx",it["uid"],"true")) is not None)
    tp=sum(a=="yes" for a,l in [ (d.get(("ptx",it["uid"],"true")),it["label"]) for it in S["ptx"]] if l=="yes")
    fp=sum(a=="yes" for a,l in [ (d.get(("ptx",it["uid"],"true")),it["label"]) for it in S["ptx"]] if l=="no")
    incons=sum(len(set(a for a,_ in x))>1 for x in img.values() if len(x)>1)
    multi=sum(len(x)>1 for x in img.values())
    # positives detected on true cond: which uids
    hits=[it["uid"] for it in S["ptx"] if it["label"]=="yes" and d.get(("ptx",it["uid"],"true"))=="yes"]
    # all-call sensitivity/specificity over every call (true+decoy) by image truth
    print(f"{v}: ptx true TP {tp}/{n_pos} FP {fp}/18 | all calls: yes on positive images {pos.count('yes')}/{len(pos)}, yes on negative {neg.count('yes')}/{len(neg)} | same-image inconsistent {incons}/{multi} | hits {hits}")
    es=[(d.get(("eff_side",it["uid"],"true")),it["label"]) for it in S["eff_side"]]
    print("   eff_side true: left-label acc", sum(a==l for a,l in es if l=="left"),"/15 right-label acc",sum(a==l for a,l in es if l=="right"),"/15")

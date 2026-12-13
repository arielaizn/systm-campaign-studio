"""Compile local briefs, keeping a single hashed campaign anchor. Python 3.9+."""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path

def check(ok, problem):
    if not ok:
        raise ValueError(problem)

def clean(obj):
    return isinstance(obj,str) and bool(obj.strip())

def compile_briefs(source, target):
    conf=json.loads(source.read_text(encoding="utf-8"))
    check(set(conf)=={"series","anchor","look","shots"} and clean(conf["series"]), "Check series, anchor, look and shots")
    required=("identity","hair","makeup","wardrobe","product","light")
    lock=conf["look"]
    check(set(lock)==set(required) and all(map(clean,lock.values())), "Incomplete series look")
    anchor=(source.resolve().parent/conf["anchor"]).resolve(strict=True)
    check(anchor.is_file() and anchor.stat().st_size>0, "Missing anchor")
    digest=hashlib.sha256(anchor.read_bytes()).hexdigest()
    base="One new photograph with the supplied master as visual reference. Lock the look.\n"+"\n".join(lock[k] for k in required)
    seen,ids,records=set(),set(),[]
    check(conf["shots"],"Provide at least one shot")
    for row in conf["shots"]:
        check(set(row)=={"id","frame","action","focus"} and all(map(clean,row.values())), "Shot fields are id, frame, action and focus only")
        k=row["id"]
        check(re.fullmatch(r"[a-zA-Z0-9_-]{1,48}",k) and k.casefold() not in ids, "Invalid or duplicate shot ID")
        signature=unicodedata.normalize("NFKC"," ".join((row["frame"]+" "+row["action"]).casefold().split()))
        check(signature not in seen,"Duplicate frame and action")
        seen.add(signature)
        ids.add(k.casefold())
        prompt=base+"\n\n"+" ".join(row[name] for name in ("frame","action","focus"))+"\nDo not add any overlay or change the model's styling."
        records.append(dict(id=k,prompt=prompt,anchor=anchor.name,sha256=digest))
    target.mkdir(parents=True,exist_ok=False)
    for row in records:
        (target/(row["id"]+".txt")).write_text(row["prompt"]+"\n",encoding="utf-8")
    (target/"manifest.json").write_text(json.dumps(dict(series=conf["series"],briefs=records),indent=2,ensure_ascii=False),encoding="utf-8")
    return records

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("target",type=Path)
    opt=parser.parse_args()
    print(len(compile_briefs(opt.source,opt.target)),"briefs")

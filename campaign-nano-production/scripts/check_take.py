"""Read one local agy print-mode result. Never runs the generator."""
import argparse,hashlib,json,re
from pathlib import Path
from PIL import Image

def classify(stream,log=None,image=None,refs=()):
    result=None
    for line in stream.read_text(encoding="utf-8",errors="replace").splitlines():
        try:
            row=json.loads(line)
        except ValueError:
            continue
        if isinstance(row,dict) and row.get("event")=="result":
            result=row.get("result")
    data={"state":"no_terminal_event","candidate":False}
    if not isinstance(result,dict):
        return data
    response=str(result.get("response",""))
    data["cli_status"]=result.get("status")
    diagnostics=""
    if log:
        diagnostics="\n".join(x for x in log.read_text(encoding="utf-8",errors="replace").splitlines()
                              if "generate_image.go" in x and "error generating image" in x.lower())
    reported=diagnostics+"\n"+response
    reset=re.search(r"reset after\s+([0-9hms.]+)",reported,re.I)
    model=re.search(r"for model\s+([a-zA-Z0-9_-]+)",diagnostics)
    if model:data["attempted_route_in_error"]=model[1]
    if reset:data["reset_interval"]=reset[1].rstrip(".")
    if image and image.is_file():
        try:
            with Image.open(image) as im:
                im.load()
                data.update(format=im.format,width=im.width,height=im.height)
        except (OSError,ValueError):
            data["state"]="decode_failed"
            return data
        digest=hashlib.sha256(image.read_bytes()).hexdigest()
        data["sha256"]=digest
        if any(hashlib.sha256(p.read_bytes()).hexdigest()==digest for p in refs):
            data["state"]="duplicate_input"
        elif image.name not in response or result.get("status")!="SUCCESS":
            data["state"]="reconcile_origin"
        else:
            data.update(state="visual_review_required",candidate=True)
        return data
    if "429" in reported or reset:data["state"]="quota_or_rate"
    elif "503" in reported or "No capacity available" in reported:data["state"]="unavailable"
    else:data["state"]="inspect_missing_image"
    return data

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stream",type=Path)
    parser.add_argument("--image",type=Path)
    parser.add_argument("--reference",action="append",type=Path,default=[])
    parser.add_argument("--log",type=Path)
    a=parser.parse_args()
    r=classify(a.stream,a.log,a.image,a.reference)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    raise SystemExit(0 if r["candidate"] else 2)

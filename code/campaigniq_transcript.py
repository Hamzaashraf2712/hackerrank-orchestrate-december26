"""Create the required transcript archive from real, user-reviewed exports.

No fake or placeholder transcript accepted. Keep transcript files out of Git.
Run: python code/campaigniq_transcript.py --log log.txt --traces agent-trace --dest .
"""
import argparse,io,zipfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--log",type=Path,required=True)
    p.add_argument("--traces",type=Path,required=True)
    p.add_argument("--dest",type=Path,default=Path("."))
    p.add_argument("--reviewed",action="store_true",help="Confirm that the supplied exports have been inspected for credentials and relevance.")
    a=p.parse_args()
    if not a.reviewed:raise SystemExit("Review/redact real session exports first; then pass --reviewed.")
    if not a.log.is_file() or not a.log.stat().st_size:raise SystemExit("Real development log required.")
    files=[f for f in a.traces.rglob("*") if f.is_file() and not f.is_symlink()]
    if not files or not any(f.stat().st_size for f in files):raise SystemExit("Real coding-agent exports required.")
    forbidden={"auth.json","config.toml",".env","credentials.json","id_rsa","id_ed25519"}
    if any(f.name.lower() in forbidden for f in files):raise SystemExit("Credential/config files must not be included.")
    a.dest.mkdir(parents=True,exist_ok=True)
    inner=a.dest/"agent-trace.zip"
    with zipfile.ZipFile(inner,"w",zipfile.ZIP_DEFLATED) as z:
        for f in sorted(files):z.write(f,Path("agent-trace")/f.relative_to(a.traces))
    with zipfile.ZipFile(inner) as z:
        if z.testzip() is not None:raise ValueError("Bad trace archive")
    outer=a.dest/"chat_transcript.zip"
    with zipfile.ZipFile(outer,"w",zipfile.ZIP_DEFLATED) as z:
        z.write(a.log,"log.txt");z.write(inner,"agent-trace.zip")
    with zipfile.ZipFile(outer) as z:
        if set(z.namelist())!={"log.txt","agent-trace.zip"} or z.testzip() is not None:raise ValueError("Bad submission archive")
        with zipfile.ZipFile(io.BytesIO(z.read("agent-trace.zip"))) as t:
            if t.testzip() is not None:raise ValueError("Bad embedded trace archive")
    print("Created and verified chat_transcript.zip from supplied real exports.")

if __name__=="__main__":main()

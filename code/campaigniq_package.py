"""Package reproducible candidate artifacts; never pretend a local audit is official scoring."""
import argparse,csv,json,shutil,zipfile
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path("."));p.add_argument("--run",type=Path,default=Path("build/scored"));p.add_argument("--dest",type=Path,default=Path("build/submission"));a=p.parse_args()
    root=a.root;run=a.run;dest=a.dest;dest.mkdir(parents=True,exist_ok=True)
    audit=json.loads((run/"audit.json").read_text());reviews=json.loads((run/"baseline_review.json").read_text())
    byid={r["case_id"]:r for r in reviews}
    with (root/"dataset/marketing_requests.csv").open(encoding="utf-8-sig",newline="") as f: expected={r["case_id"] for r in csv.DictReader(f)}
    with (run/"baseline_output.csv").open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
    if len(rows)!=500 or {r["case_id"] for r in rows}!=expected or len(audit)!=500 or {r["case_id"] for r in audit}!=expected:raise ValueError("Incomplete run")
    if any(r["errors"] for r in audit):raise ValueError("Structural violations; fix and rerun")
    stage=dest/"stage"
    if stage.exists():shutil.rmtree(stage)
    stage.mkdir()
    for f in (root/"code").glob("campaigniq_*.py"):shutil.copy2(f,stage/f.name)
    for name in ("README.md","requirements.txt","main.py"):
        shutil.copy2(root/"code"/name,stage/name)
    ev=stage/"evaluation";ev.mkdir()
    shutil.copy2(run/"baseline_trace.jsonl",ev/"scored_trace.jsonl")
    lines=["# Independent evaluation","", "Local structural audit only; not official competition accuracy. Semantic and media review is incomplete.","",
           "| Case | Verdict | Evidence and reasoning limitations |","|---|---|---|"]
    for r in audit:
        issues=byid[r["case_id"]]["issues"]
        msg="; ".join(issues+r["notes"]).replace("|","/").replace("\n"," ")
        lines.append("| "+r["case_id"]+" | "+("REVIEW REQUIRED" if issues else "STRUCTURAL PASS / SEMANTIC UNVERIFIED")+" | "+msg+" |")
    (ev/"evaluation.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    (ev/"usage_report.md").write_text("# Runtime model usage\n\nThe deterministic Python scored run made no model API calls.\n\n- Requests: 500\n- Runtime model calls: 0\n- Input tokens: 0\n- Output tokens: 0\n- Total model tokens: 0\n- Average model tokens per request: 0\n- Estimated total model API cost: USD 0\n- Estimated model API cost per request: USD 0\n\nExcludes development-assistant usage and GitHub runner costs. No runtime multimodal model was used.\n",encoding="utf-8")
    shutil.copy2(run/"baseline_output.csv",dest/"output.csv")
    z=dest/"code.zip"
    with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(stage.rglob("*")):
            if f.is_file():archive.write(f,f.relative_to(stage))
    with zipfile.ZipFile(z) as archive:
        assert archive.testzip() is None
        assert {"main.py","README.md","requirements.txt","evaluation/evaluation.md","evaluation/usage_report.md","evaluation/scored_trace.jsonl"}<=set(archive.namelist())
    (dest/"READINESS.txt").write_text("Candidate artifacts only. Structural checks passed; semantic correctness and actual creative inspection are unverified. The authentic development log and exported coding-agent sessions must be supplied separately. Do not submit this candidate as a verified final solution.\n",encoding="utf-8")
    print("Packaged candidate code.zip and output.csv; transcript export remains required.")
if __name__=="__main__":main()

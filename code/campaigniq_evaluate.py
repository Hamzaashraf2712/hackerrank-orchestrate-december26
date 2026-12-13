"""Independent audit of generated allocations against source SQLite evidence.

Run after baseline: python code/campaigniq_evaluate.py --output build/campaigniq/baseline_output.csv
This is a structural/evidence audit, not the official scoring engine.
"""
import argparse
import csv
import json
import math
import sqlite3
from collections import defaultdict
from pathlib import Path

HEADER="case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale".split(",")

def load_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def audit(root, requests, output):
    con=sqlite3.connect(":memory:")
    con.row_factory=sqlite3.Row
    for alias in ("case_scopes","delivery_report","outcome_reports","secondary_reports","ad_limits","ads"):
        con.execute("ATTACH DATABASE ? AS "+alias,((root/(alias+".sqlite")).resolve().as_uri()+"?mode=ro",))
    results=[]
    by_id=defaultdict(list)
    for row in output: by_id[row["case_id"]].append(row)
    def select(sql,args):
        return con.execute(sql,args).fetchall()
    for req in requests:
        cid=req["case_id"]; cutoff=req["as_of"]; budget=float(req["budget_usd"]); errors=[]; notes=[]
        rows=by_id.pop(cid,[])
        if len(rows)!=1:
            results.append({"case_id":cid,"errors":["Expected one output row; got "+str(len(rows))],"notes":[]});continue
        row=rows[0]
        try:
            if list(row)!=HEADER: errors.append("Incorrect header")
            parsed={k:json.loads(row[k]) for k in HEADER if k.endswith("_json")}
            if not all(isinstance(v,list) and all(isinstance(x,dict) for x in v) for v in parsed.values()): raise ValueError("JSON fields must be arrays of objects")
            unallocated=float(row["unallocated_budget_usd"])
            if not math.isfinite(unallocated) or unallocated<0: errors.append("Invalid unallocated budget")
            total=unallocated; per_scope=defaultdict(float); per_ad=defaultdict(float)
            for a in parsed["allocations_json"]:
                sid=a["scope"]["scope_id"]; ad=a["ad_variant_id"]; amount=float(a["allocation_usd"])
                if not math.isfinite(amount) or amount<=0: errors.append("Invalid allocation amount");continue
                total+=amount; per_scope[sid]+=amount; per_ad[(sid,ad)]+=amount
            if not math.isfinite(total) or abs(total-budget)>0.005: errors.append("Budget does not reconcile")
            for sid, amount in per_scope.items():
                scopes=select("SELECT * FROM case_scopes.case_scopes WHERE scope_id=? AND case_id=?",(sid,cid))
                if not scopes or scopes[0]["eligible"]!=1: errors.append("Ineligible scope "+sid)
                elif scopes[0]["max_spend_usd"] is not None and amount>scopes[0]["max_spend_usd"]+0.005: errors.append("Scope cap exceeded "+sid)
            for (sid,ad), amount in per_ad.items():
                if not select("SELECT 1 FROM ads.ads WHERE ad_id=? AND campaign_id=? AND ad_source='campaign'",(ad,req["campaign_id"])): errors.append("Wrong campaign/peer ad "+ad)
                ds=select("SELECT * FROM delivery_report.delivery_report WHERE scope_id=? AND ad_id=? AND delivery_date<=?",(sid,ad,cutoff))
                if not ds: errors.append("No historical delivery "+sid+"/"+ad);continue
                count=0; spend=0; num=0; den=0; valid=True; windows=set()
                for d in ds:
                    did=d["delivery_id"];spend+=d["spend_usd"]
                    o=select("SELECT * FROM outcome_reports.outcome_reports WHERE delivery_id=? AND event=? AND stage='outcome' AND reported_on<=? ORDER BY reported_on DESC LIMIT 1",(did,req["success_event"],cutoff))
                    s=select("SELECT * FROM secondary_reports.secondary_reports WHERE delivery_id=? AND metric=? AND reported_on<=? ORDER BY reported_on DESC LIMIT 1",(did,req["secondary_metric"],cutoff))
                    if not o or o[0]["count"] is None or o[0]["settles_on"] or not s or s[0]["numerator"] is None or not s[0]["denominator"] or s[0]["settles_on"]:
                        valid=False;continue
                    count+=o[0]["count"];num+=s[0]["numerator"];den+=s[0]["denominator"];windows.add(s[0]["window_days"])
                if not valid or not den or not spend or len(windows)!=1: errors.append("Unestablished metrics for funded "+sid+"/"+ad)
                else:
                    rate=100*num/den; limit=float(req["secondary_limit_pct"]);op=req["secondary_operator"]
                    if not {"<=":rate<=limit,">=":rate>=limit,"<":rate<limit,">":rate>limit,"=":rate==limit,"==":rate==limit}.get(op,False): errors.append("Secondary limit violated "+sid+"/"+ad)
                for field in ("max_spend_usd","remaining_capacity"):
                    caps=select("SELECT "+field+" AS cap,effective_on,reported_on FROM ad_limits.ad_limits WHERE scope_id=? AND ad_id=? AND reported_on<=? AND effective_on<=? AND "+field+" IS NOT NULL ORDER BY effective_on DESC,reported_on DESC",(sid,ad,cutoff,cutoff))
                    if caps:
                        first=caps[0]; cap=min(x["cap"] for x in caps if (x["effective_on"],x["reported_on"])==(first["effective_on"],first["reported_on"]))
                        if field=="max_spend_usd" and amount>cap+0.005: errors.append("Ad spend cap exceeded "+ad)
                        if field=="remaining_capacity" and valid and spend and amount*count/spend>cap+1e-7: errors.append("Projected capacity exceeded "+ad)
            if not row["rationale"].strip(): errors.append("Empty rationale")
            if "Review required" in row["rationale"]: notes.append("Agent marked unresolved constraints")
            notes.append("Creative grounding, causal inference and request-specific constraints require semantic evaluation.")
        except (ValueError,KeyError,TypeError,OverflowError) as exc:
            errors.append("Malformed row: "+str(exc))
        results.append({"case_id":cid,"errors":errors,"notes":notes})
    if by_id: results.append({"case_id":"unexpected IDs","errors":sorted(by_id),"notes":[]})
    con.close()
    return results

def main():
    p=argparse.ArgumentParser();p.add_argument("--dataset",type=Path,default=Path("dataset"));p.add_argument("--requests",default="marketing_requests.csv");p.add_argument("--output",type=Path,required=True);p.add_argument("--report",type=Path,default=Path("build/campaigniq/independent_audit.json"));a=p.parse_args()
    report=audit(a.dataset,load_csv(a.dataset/a.requests),load_csv(a.output))
    a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2),encoding="utf-8")
    fails=sum(bool(x["errors"]) for x in report)
    print(f"Independent structural audit: {len(report)-fails}/{len(report)} records without detected structural violations. Not an official score.")
    raise SystemExit(1 if fails else 0)

if __name__=="__main__":main()

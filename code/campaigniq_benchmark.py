"""Compare generated worked-example decisions with official examples; not official scoring."""
import argparse,csv,json
from pathlib import Path

def load(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        return {r["case_id"]:r for r in csv.DictReader(f)}

def allocations(r):
    out={}
    for a in json.loads(r["allocations_json"]):
        k=(a["ad_variant_id"],a["scope"]["scope_id"])
        out[k]=out.get(k,0)+round(float(a["allocation_usd"])*100)
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--actual",default="build/sample/baseline_output.csv")
    p.add_argument("--expected",default="dataset/sample_output.csv")
    p.add_argument("--report",default="build/sample/benchmark.json")
    a=p.parse_args(); actual=load(a.actual); expected=load(a.expected)
    report=[]
    for cid,e in expected.items():
        if cid not in actual:
            report.append({"case_id":cid,"exact_allocation":False,"error":"missing answer"});continue
        g=actual[cid];x=allocations(e);y=allocations(g)
        delta=sum(abs(x.get(k,0)-y.get(k,0)) for k in x.keys()|y.keys())
        left=abs(round(float(e["unallocated_budget_usd"])*100)-round(float(g["unallocated_budget_usd"])*100))
        exact=delta==0 and left==0
        def key(m):return (m["ad_variant_id"],m["scope"]["scope_id"])
        em={key(m):m for m in json.loads(e["decision_metrics_json"])}
        gm={key(m):m for m in json.loads(g["decision_metrics_json"])}
        matched=0;total=0
        for k,m in em.items():
            for field in ("primary","secondary"):
                total+=1;v=m[field];w=gm.get(k,{}).get(field,{})
                pval=v.get("value");qval=w.get("value")
                ok=(pval is None and qval is None) or (pval is not None and qval is not None and abs(float(pval)-float(qval))<=.011)
                if ok and v.get("status")==w.get("status"):matched+=1
        report.append({"case_id":cid,"exact_allocation":exact,"allocation_distance_usd":(delta+left)/200,
            "metrics_matching":matched,"metrics_expected":total,
            "expected_allocations":json.loads(e["allocations_json"]),"actual_allocations":json.loads(g["allocations_json"]),
            "expected_creative_count":len(json.loads(e["creative_recommendations_json"])),"actual_creative_count":len(json.loads(g["creative_recommendations_json"])),
            "expected_comparison_count":len(json.loads(e["comparisons_json"])),"actual_comparison_count":len(json.loads(g["comparisons_json"]))})
    summary={"cases":len(report),"exact_allocation":sum(r["exact_allocation"] for r in report),
        "metric_matches":sum(r.get("metrics_matching",0) for r in report),"metric_total":sum(r.get("metrics_expected",0) for r in report)}
    path=Path(a.report);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps({"summary":summary,"cases":report},indent=2),encoding="utf-8")
    print("WORKED EXAMPLE BENCHMARK",json.dumps(summary))
    for r in report:
        if not r["exact_allocation"]:print("ALLOCATION DIFFERENCE",json.dumps(r))
if __name__=="__main__":main()

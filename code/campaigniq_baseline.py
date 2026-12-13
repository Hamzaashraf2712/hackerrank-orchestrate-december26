"""CampaignIQ v0.1: conservative evidence-backed baseline, not final submission.
Run from repository root: python code/campaigniq_baseline.py --dataset dataset --out build/campaigniq
Uses only Python standard library. Does not pretend to inspect media or resolve complex request notes.
"""
import argparse
import csv
import json
import math
import re
import sqlite3
from collections import defaultdict
from pathlib import Path
from campaigniq_comparisons import reconstruct
from campaigniq_rules import current_notes, finance_notes, booking_price, shared_cap, enrich
from campaigniq_creative import approval, creative_evidence
from campaigniq_media_catalog import signed_approval

HEADER = "case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale".split(",")
OPS = {"<=": lambda a,b:a<=b, ">=": lambda a,b:a>=b, "<": lambda a,b:a<b, ">":lambda a,b:a>b, "=":lambda a,b:a==b, "==":lambda a,b:a==b}
DBS = ("case_scopes","delivery_report","outcome_reports","secondary_reports","ad_limits","ads","ab_tests","video_segment_metrics")

def read_db(root, name):
    with sqlite3.connect((root / (name+".sqlite")).resolve().as_uri()+"?mode=ro", uri=True) as con:
        con.row_factory=sqlite3.Row
        return [dict(row) for row in con.execute('SELECT * FROM "'+name+'"')]

def group(rows,*keys):
    out=defaultdict(list)
    for row in rows:
        out[tuple(row[k] for k in keys)].append(row)
    return out

def latest(rows, cutoff):
    visible=[r for r in rows if r["reported_on"]<=cutoff]
    return max(visible,key=lambda r:r["reported_on"],default=None)

def number(v):
    return float(v) if v not in ("",None) else None

def status(rows, value):
    if not rows or any(r is None for r in rows): return "unavailable"
    if any(r.get("settles_on") for r in rows): return "pending"
    return "confirmed" if value is not None else "unavailable"

def floor_cents(x):
    return math.floor(max(0,x)*100+1e-7)/100

def signed_terms(q):
    # Handles explicit per-ad signed dollar contributions in case_36-type requests.
    return {ad:float(v) for v,ad in re.findall(r"\$([\d.]+)\s+per qualifying (?:unit|order|outcome)\s+for\s+(ad_\d+)",q,re.I)}

def project_net(amount, spend, outcomes, contribution, incentive=0):
    units=math.floor(amount*outcomes/spend+1e-10)
    return units,round(units*(contribution-incentive)-amount,2)

class Engine:
    def __init__(self,root):
        data={name:read_db(root,name) for name in DBS}
        self.scopes=group(data["case_scopes"],"case_id")
        self.deliveries=group(data["delivery_report"],"scope_id")
        self.outcomes=group(data["outcome_reports"],"delivery_id","event")
        self.secondary=group(data["secondary_reports"],"delivery_id","metric")
        self.limits=group(data["ad_limits"],"scope_id","ad_id")
        self.ads={r["ad_id"]:r for r in data["ads"]}
        self.tests=group(data["ab_tests"],"delivery_id")
        self.segments=group(data["video_segment_metrics"],"delivery_id")

    def solve(self,r):
        cutoff=r["as_of"]; budget=float(r["budget_usd"]); limit=float(r["secondary_limit_pct"])
        objective=r["objective"]; operator=r["secondary_operator"]; q=r["question"]
        refs={r["case_id"]:"Request budget, outcome definition, reporting cutoff and secondary limit."}
        issues=[]; metrics=[]; candidates=[]; comparison_ids=set(); video_ids=set()
        terms=signed_terms(q); common_value=number(r["outcome_value_usd"])
        incentive=number(r["incentive_cost_usd"]) or 0
        min_match=re.search(r"at least (\d+) confirmed outcomes",q,re.I)
        minimum=int(min_match.group(1)) if min_match else 1
        if operator not in OPS: issues.append("Unsupported secondary operator")
        if objective not in ("net_value","cost_per_outcome","max_confirmed_outcomes"): issues.append("Unsupported objective")
        complex_note=bool(re.search(r"no partial blocks|signed booking|signed .*quote|full-budget alternatives|assignment audit|placement approval|clearance|reference extract|confidence|uncertainty|holdout|incremental|published and effective",q,re.I))
        explicit_full=bool(re.search(r"one more \$[\d.]+ block|full-budget alternatives",q,re.I))
        indivisible=bool(re.search(r"no partial blocks|at most one complete block",q,re.I))
        shared_ads, shared_limit=shared_cap(q,cutoff)
        approved_ads, approval_cue=approval(self,r)
        has_clearance=False
        if approved_ads is not None:
            refs[r["case_id"]]="Request including required creative cue: "+approval_cue
            if not approved_ads: issues.append("No unambiguous catalog match for required creative cue.")
        if complex_note and not (indivisible or explicit_full or re.search(r"reference extract|signed .*quote",q,re.I)): issues.append("Request-specific terms require review; baseline does not establish all special constraints.")
        for s in self.scopes.get((r["case_id"],),[]):
            sid=s["scope_id"]; refs[sid]="Scope eligibility and maximum spend."
            ds=[d for d in self.deliveries.get((sid,),[]) if d["delivery_date"]<=cutoff]
            for (ad,), deliveries in group(ds,"ad_id").items():
                a=self.ads.get(ad)
                if not a or a["campaign_id"]!=r["campaign_id"] or a["ad_source"]!="campaign": continue
                ors=[]; srs=[]
                for d in deliveries:
                    did=d["delivery_id"]; refs[did]="Historical delivery and spend."
                    o=latest([x for x in self.outcomes.get((did,r["success_event"]),[]) if x["stage"]=="outcome"],cutoff)
                    t=latest(self.secondary.get((did,r["secondary_metric"]),[]),cutoff)
                    ors.append(o); srs.append(t)
                    for record in (o,t):
                        if record: refs[record["report_id"]]="Latest matching report visible at cutoff."
                    comparison_ids.update(x["comparison_id"] for x in self.tests.get((did,),[]) if x["reported_on"]<=cutoff)
                    video_ids.update(x["segment_report_id"] for x in self.segments.get((did,),[]) if x["reported_on"]<=cutoff)
                spend=sum(d["spend_usd"] for d in deliveries)
                count=sum(x["count"] for x in ors) if all(x is not None and x["count"] is not None for x in ors) else None
                den=sum(x["denominator"] for x in srs) if all(x is not None and x["denominator"] is not None for x in srs) else None
                num=sum(x["numerator"] for x in srs) if all(x is not None and x["numerator"] is not None for x in srs) else None
                rate=100*num/den if num is not None and den else None
                os=status(ors,count); ss=status(srs,rate)
                passed=OPS[operator](rate,limit) if rate is not None and ss=="confirmed" and operator in OPS else None
                notes=current_notes(self,sid,ad,cutoff)
                value=terms.get(ad,finance_notes(notes))
                if value is None: value=common_value
                if len({x["window_days"] for x in srs if x is not None})>1: passed=None; ss="partial_window"
                for note in notes: refs[note["limit_id"]]="Latest visible effective terms: "+note["reason"]
                if objective=="cost_per_outcome": primary=spend/count if count else None; unit="USD"
                elif objective=="max_confirmed_outcomes": primary=count; unit="count"
                else: primary=count*(value-incentive)-spend if count is not None and value is not None else None; unit="USD"
                ps=os if primary is not None or os=="pending" else "unavailable"
                m={"ad_variant_id":ad,"scope":{"scope_id":sid},"spend_usd":spend,"qualifying_outcomes":count,"outcome_status":os,"secondary_numerator":num,"secondary_denominator":den,
                   "primary":{"name":objective,"value":round(primary,4) if primary is not None else None,"unit":unit,"status":ps},
                   "secondary":{"name":r["secondary_metric"],"value":round(rate,4) if rate is not None else None,"unit":"percent","status":ss,"operator":operator,"limit":limit,"meets_limit":passed}}
                signed_ok, signed_reason=signed_approval(self,a,deliveries,notes,cutoff)
                if signed_ok is not None:
                    m["placement_approved"]=signed_ok
                    m["placement_reason"]=signed_reason
                    refs[ad]="Catalog asset/copy checked against current signed placement terms."
                metrics.append(m)
                if signed_ok is False: continue
                if signed_ok is True: has_clearance=True
                if approved_ads is not None and ad not in approved_ads: continue
                if re.search(r"clearance|assignment audit",q,re.I):
                    if signed_ok is not True and not any(re.search(r"only cleared render|signed.*clearance",n["reason"],re.I) for n in notes): continue
                    has_clearance=True
                if not s["eligible"] or passed is not True or os!="confirmed" or count is None or count<minimum or spend<=0: continue
                cap=min(budget,s["max_spend_usd"] if s["max_spend_usd"] is not None else 0)
                # Latest applicable limit per field, conservatively using minimum for same-date conflicts.
                valid=[x for x in self.limits.get((sid,ad),[]) if x["reported_on"]<=cutoff and x["effective_on"]<=cutoff]
                for field in ("max_spend_usd","remaining_capacity"):
                    applicable=[x for x in valid if x[field] is not None]
                    if applicable:
                        date=max((x["effective_on"],x["reported_on"]) for x in applicable)
                        current=[x for x in applicable if (x["effective_on"],x["reported_on"])==date]
                        for x in current: refs[x["limit_id"]]="Applicable ad limit at cutoff."
                        bound=min(x[field] for x in current)
                        cap=min(cap,bound if field=="max_spend_usd" else bound*spend/count)
                if shared_limit is not None and ad in shared_ads: cap=min(cap,shared_limit)
                if indivisible or explicit_full:
                    price=booking_price(notes) if indivisible else budget
                    if price is None or price<=0 or price>cap+1e-8: continue
                    units=math.floor(price*count/spend+1e-10)
                    m["projected_qualifying_outcomes"]=units
                    m["booking_price_usd"]=price
                    if objective=="net_value":
                        if value is None: continue
                        _,net=project_net(price,spend,count,value,incentive)
                        m["projected_net_value_usd"]=net
                        m["contribution_per_outcome_usd"]=value
                        score=net
                    else: score=units
                    if score>0: candidates.append((score,ad,sid,price,s["max_spend_usd"]))
                    continue
                if objective=="net_value":
                    if value is None: continue
                    score=count*(value-incentive)/spend-1
                    if explicit_full and cap+1e-8>=budget:
                        _,net=project_net(budget,spend,count,value,incentive); score=net/budget if budget else 0
                elif objective in ("cost_per_outcome","max_confirmed_outcomes"): score=count/spend
                else: continue
                if score>0 and cap>0: candidates.append((score,ad,sid,cap,s["max_spend_usd"]))
        comparisons, comparison_refs = reconstruct(self, r)
        refs.update(comparison_refs)
        if comparison_ids: issues.append("Completed comparisons reconstructed; causal interpretation and assignment audit still require review.")
        if video_ids: issues.append("Video segments require served-window and semantic review; sampled visual evidence is included where available.")
        if re.search(r"creative|test|opening|caption|peer|benchmark",q,re.I): issues.append("Creative/test/peer semantic evidence requires review.")
        remaining=budget; allocations=[]; used=defaultdict(float)
        # Rank eligible placements; capacity and total-budget checks remain explicit.
        # Do not recommend partial rollout for complex, unimplemented booking constraints.
        supported_special=(indivisible or explicit_full or bool(re.search(r"reference extract|signed .*quote",q,re.I))) and not re.search(r"placement approval|clearance|assignment audit",q,re.I)
        supported_special=supported_special or bool(approved_ads) or has_clearance
        shared_used=0
        if not complex_note or supported_special:
            for score,ad,sid,cap,scope_cap in sorted(candidates,key=lambda x:(-x[0],x[1],x[2])):
                if explicit_full and cap+1e-8<budget: continue
                amount=floor_cents(min(remaining,cap,scope_cap-used[sid]))
                if shared_limit is not None and ad in shared_ads: amount=floor_cents(min(amount,shared_limit-shared_used))
                if indivisible and abs(amount-cap)>0.005: continue
                if amount<=0 or (explicit_full and amount+1e-8<budget): continue
                allocations.append({"ad_variant_id":ad,"scope":{"scope_id":sid},"allocation_usd":amount})
                remaining=round(remaining-amount,2); used[sid]+=amount
                if ad in shared_ads: shared_used+=amount
                if explicit_full or indivisible: break
        result={"case_id":r["case_id"],"allocations_json":allocations,"unallocated_budget_usd":remaining,"decision_metrics_json":metrics,
                "creative_recommendations_json":[],"comparisons_json":comparisons,"evidence_refs_json":[{"source_id":k,"detail":v} for k,v in sorted(refs.items())],
                "rationale":"Baseline: prioritize confirmed qualifying outcome yield or positive net value, require settled secondary metric to pass, and respect visible scope/ad caps. "+("Review required: "+" ".join(issues) if issues else "No unsupported spending allocated.")}
        recs,proposed,detail,extra=enrich(self,r,result,refs)
        issues.extend(extra)
        visual_recs, visual_messages=creative_evidence(self,r,result,refs)
        result["creative_recommendations_json"]=recs+visual_recs
        if visual_messages: detail+=" "+" ".join(visual_messages)
        if approval_cue and approved_ads: detail+=" Current allocation is filtered by the required catalog cue: "+approval_cue+"."
        for m in metrics:
            if m.get("placement_approved") is not None:
                detail+=f" {m['ad_variant_id']} placement approval: {m['placement_approved']}; {m['placement_reason']}"
        result["comparisons_json"].extend(proposed)
        result["evidence_refs_json"]=[{"source_id":k,"detail":v} for k,v in sorted(refs.items())]
        if detail: result["rationale"]=detail+" "+result["rationale"]
        if abs(sum(x["allocation_usd"] for x in allocations)+remaining-budget)>0.005: raise ValueError("budget mismatch")
        return result,issues

def main():
    p=argparse.ArgumentParser();p.add_argument("--dataset",type=Path,default=Path("dataset"));p.add_argument("--out",type=Path,default=Path("build/campaigniq"));p.add_argument("--requests",default="marketing_requests.csv");p.add_argument("--limit",type=int);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True); engine=Engine(a.dataset)
    with (a.dataset/a.requests).open(encoding="utf-8-sig",newline="") as f: requests=list(csv.DictReader(f))
    if a.limit is not None: requests=requests[:a.limit]
    seen=set(); report=[]
    with (a.out/"baseline_output.csv").open("w",encoding="utf-8",newline="") as f,(a.out/"baseline_trace.jsonl").open("w",encoding="utf-8") as trace:
        w=csv.DictWriter(f,fieldnames=HEADER,lineterminator="\n");w.writeheader()
        for r in requests:
            if r["case_id"] in seen: raise ValueError("duplicate case id")
            seen.add(r["case_id"]); result,issues=engine.solve(r)
            trace.write(json.dumps({"request":r,"decision":result,"limitations":issues},ensure_ascii=False)+"\n")
            w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False) if k.endswith("_json") else v for k,v in result.items()})
            report.append({"case_id":r["case_id"],"verdict":"review_required" if issues else "structural_checks_only","issues":issues})
    (a.out/"baseline_review.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Processed {len(seen)} requests; {sum(bool(x['issues']) for x in report)} flagged for review. Not a final submission.")

if __name__=="__main__": main()

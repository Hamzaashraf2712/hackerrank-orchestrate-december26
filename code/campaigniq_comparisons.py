"""Assigned-arm evidence reconstruction; descriptive, not causal."""
from collections import defaultdict

def visible_latest(rows, cutoff):
    return max((r for r in rows if r["reported_on"] <= cutoff),
               key=lambda r:r["reported_on"], default=None)

def reconstruct(engine, request):
    cutoff=request["as_of"]
    scope_ids={s["scope_id"] for s in engine.scopes.get((request["case_id"],),[])}
    deliveries={d["delivery_id"]:d for ds in engine.deliveries.values() for d in ds if d["delivery_date"]<=cutoff}
    local_ids={k for k,d in deliveries.items() if d["scope_id"] in scope_ids}
    relevant={t["comparison_id"] for did in local_ids for t in engine.tests.get((did,),[]) if t["reported_on"]<=cutoff}
    groups=defaultdict(list)
    for ts in engine.tests.values():
        for t in ts:
            if t["comparison_id"] in relevant and t["reported_on"]<=cutoff:
                groups[t["comparison_id"]].append(t)
    result=[]; refs={}
    for cid, records in sorted(groups.items()):
        arms=defaultdict(set); all_ids=set()
        for t in records:
            arms[t["arm_id"]].add(t["delivery_id"])
            all_ids.add(t["delivery_id"])
        if len(arms)<2: continue
        shared=sum(len(ids) for ids in arms.values())!=len(all_ids)
        summaries=[]; stats=[]
        for arm, ids in sorted(arms.items()):
            spend=0; counts=[]; nums=[]; dens=[]; pending=False; windows=set()
            for did in sorted(ids):
                d=deliveries.get(did)
                if d is None:
                    counts.append(None); nums.append(None); dens.append(None); continue
                spend+=d["spend_usd"]; refs[did]="Assigned delivery in "+cid
                o=visible_latest([x for x in engine.outcomes.get((did,request["success_event"]),[]) if x["stage"]=="outcome"],cutoff)
                s=visible_latest(engine.secondary.get((did,request["secondary_metric"]),[]),cutoff)
                counts.append(o["count"] if o else None);nums.append(s["numerator"] if s else None);dens.append(s["denominator"] if s else None)
                if s: windows.add(s["window_days"])
                for x in (o,s):
                    if x:
                        refs[x["report_id"]]="Visible assigned-arm report in "+cid
                        pending=pending or bool(x.get("settles_on"))
            def total(xs):
                return sum(xs) if xs and all(x is not None for x in xs) else None
            count=total(counts); num=total(nums); den=total(dens)
            rate=100*num/den if num is not None and den and len(windows)==1 else None
            cpa=spend/count if count else None
            op=request["secondary_operator"]; limit=float(request["secondary_limit_pct"])
            pass_limit=None if rate is None else {"<=":rate<=limit,">=":rate>=limit,"<":rate<limit,">":rate>limit,"=":rate==limit,"==":rate==limit}.get(op)
            stats.append({"arm_id":arm,"delivery_ids":sorted(ids),"spend_usd":round(spend,2),"qualifying_outcomes":count,"cost_per_outcome":round(cpa,4) if cpa is not None else None,"secondary_numerator":num,"secondary_denominator":den,"secondary_rate_pct":round(rate,4) if rate is not None else None,"meets_limit":pass_limit,"pending":pending})
            summaries.append(f"{arm} ({', '.join(sorted(ids))}): spend USD {spend:.2f}, qualifying outcomes {count}, cost/outcome {cpa}, secondary {num}/{den} = {rate}%, limit pass={pass_limit}, pending={pending}")
        varied=sorted({t["changed_element"] for t in records if t["changed_element"]})
        held=sorted({t["held_fixed"] for t in records if t["held_fixed"]})
        assignment=sorted({t["assignment_method"] for t in records if t["assignment_method"]})
        caution="Overlapping assigned deliveries; do not infer causal effect." if shared else "These are assigned-arm descriptive results. Do not credit a single creative element without verifying the assignment and isolated changes."
        result.append({"status":"analyzed","comparison_id":cid,"arms":sorted(arms),"varied":varied,"held_fixed":held,"finding":"; ".join(summaries)+". "+caution,"arm_metrics":stats,"assignment_evidence":assignment})
        refs[cid]="Recorded assignment and comparison design visible by cutoff."
    return result,refs

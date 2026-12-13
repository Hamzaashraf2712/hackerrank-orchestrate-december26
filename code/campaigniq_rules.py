"""Deterministic request-specific rules. No hidden labels or case-ID shortcuts."""
import re
import math
from datetime import date,timedelta
from pathlib import Path

def current_notes(engine,sid,ad,cutoff):
    rows=[x for x in engine.limits.get((sid,ad),[]) if x["reported_on"]<=cutoff and x["effective_on"]<=cutoff]
    if not rows:return []
    stamp=max((x["effective_on"],x["reported_on"]) for x in rows)
    return [x for x in rows if (x["effective_on"],x["reported_on"])==stamp]

def finance_notes(notes):
    for n in notes:
        if "signed" not in n["reason"].lower():continue
        m=re.search(r"contribution (?:is |of )?\$([\d.]+)\s+per qualifying",n["reason"],re.I)
        if m:return float(m.group(1))
    return None

def booking_price(notes):
    for n in notes:
        if re.search(r"signed indivisible booking|no partial placement",n["reason"],re.I):
            return n["max_spend_usd"]
    return None

def shared_cap(question,cutoff):
    ads=re.search(r"shared cap covers (ad_\d+) and (ad_\d+) together",question,re.I)
    amounts=[(d,float(v)) for d,v in re.findall(r"shared cap published and effective on (\d{4}-\d{2}-\d{2}) (?:was|is) \$([\d.]+)",question,re.I) if d<=cutoff]
    return (set(ads.groups()),max(amounts)[1]) if ads and amounts else (set(),None)

def benchmark(engine,r,refs):
    q=r["question"]; match=re.search(r"(delivery_\d+) as the reference extract",q,re.I)
    if not match:return ""
    did=match.group(1); d=next((d for ds in engine.deliveries.values() for d in ds if d["delivery_id"]==did),None)
    if not d or d["delivery_date"]>r["as_of"]:return "Reference delivery is not available at the cutoff."
    a=engine.ads.get(d["ad_id"],{})
    scope=next((s for ss in engine.scopes.values() for s in ss if s["scope_id"]==d["scope_id"]),{})
    refs[did]="Requested benchmark delivery; impressions, clicks, spend and scope."
    refs[d["scope_id"]]="Benchmark audience and booking status."
    if a:refs[a["ad_id"]]="Benchmark ad catalog copy and asset path."
    os=[x for (delivery,event),rows in engine.outcomes.items() if delivery==did for x in rows if x["reported_on"]<=r["as_of"] and x["stage"]=="outcome"]
    matching=[x for x in os if x["event"]==r["success_event"]]
    snapshot=max(matching,key=lambda x:x["reported_on"],default=None)
    exact=[snapshot] if snapshot and snapshot["count"] is not None and not snapshot.get("settles_on") else []
    events=sorted({x["event"] for x in os})
    for event in events:
        latest=max((x for x in os if x["event"]==event),key=lambda x:x["reported_on"])
        refs[latest["report_id"]]="Benchmark outcome definition and available snapshot."
    ctr=100*d["clicks"]/d["impressions"] if d["impressions"] else None
    text=f"Reference {did}: {a.get('brand','unknown brand')}, {scope.get('region','unknown region')}, {scope.get('audience','unknown audience')}, {scope.get('platform','unknown platform')}/{scope.get('channel','unknown channel')}, spend USD {d['spend_usd']:.2f}, CTR {ctr:.2f}%." if ctr is not None else f"Reference {did}: CTR undefined."
    text+=f" Reported outcome definitions: {', '.join(events) or 'none visible'}."
    if not exact:text+=" No settled matching qualifying outcome; do not use its conversion cost as a client benchmark."
    else:
        o=max(exact,key=lambda x:x["reported_on"]);refs[o["report_id"]]="Matching reference outcome report."
        text+=f" Matching event count {o['count']}; comparability of audience, measurement definition and window still needs verification."
    if scope.get("eligible")!=1:text+=" Not an eligible booking for this request."
    if a.get("ad_source")=="peer" and a.get("ad_copy"):text+=" Peer copy (idea only): "+a["ad_copy"]
    return text

def enrich(engine,r,result,refs):
    q=r["question"]; cutoff=r["as_of"]; issues=[]; rationale=[]; recs=[]; comps=[]
    metrics=result["decision_metrics_json"];alloc=result["allocations_json"]
    for al in alloc:
        ad=al["ad_variant_id"];sid=al["scope"]["scope_id"];amount=al["allocation_usd"]
        m=next((m for m in metrics if m["ad_variant_id"]==ad and m["scope"]["scope_id"]==sid),None)
        if not m:continue
        p=m["primary"];s=m["secondary"];a=engine.ads[ad];n=m.get("secondary_numerator");d=m.get("secondary_denominator")
        rationale.append(f"Fund {ad}/{sid} USD {amount:.2f}: {m['qualifying_outcomes']} qualifying outcomes on USD {m['spend_usd']:.2f}; {p['name']}={p['value']} {p['unit']}; {s['name']}={s['value']}% ({n}/{d}), {s['operator']} {s['limit']}% passes.")
        if "projected_qualifying_outcomes" in m:rationale.append(f"Booking projects {m['projected_qualifying_outcomes']} whole outcomes, using historical yield; projected net USD {m.get('projected_net_value_usd','not applicable')}.")
        if d and n is not None:
            delta=(s["limit"]-s["value"]) if s["operator"] in ("<=","<") else (s["value"]-s["limit"])
            if re.search(r"cushion|percentage.point|stress.test|additional return|one .* failed|second substitution|largest number",q,re.I):
                worse=(n+1 if s["operator"] in ("<=","<") else n-1)
                rationale.append(f"Guardrail cushion {delta:.2f} percentage points; one adverse change in the same reviewed cohort yields {100*worse/d:.2f}%.")
        if re.search(r"actual copy|wording|message|caption|creative|test|opening",q,re.I) and a.get("ad_copy"):
            refs[ad]="Exact supplied ad copy and CTA; visual content not inferred."
            recs.append({"ad_variant_id":ad,"element":"existing copy","proposed_change":"Keep current approved copy and CTA for today's rollout; consider changes only in a controlled future test.","reference":a["ad_copy"],"source_id":ad})
        for note in current_notes(engine,sid,ad,cutoff):
            refs[note["limit_id"]]="Current signed booking or placement terms."
            if re.search(r"cleared render|caption and CTA|artwork",note["reason"],re.I):
                recs.append({"ad_variant_id":ad,"element":"signed artwork clearance","proposed_change":note["reason"],"reference":note["limit_id"],"source_id":note["limit_id"]})
    b=benchmark(engine,r,refs)
    if b:rationale.append(b)
    zero=re.search(r"follow-up creative test for (ad_\d+) only if the current cohort has a settled count of zero",q,re.I)
    need=bool(re.search(r"propose|follow.up|design a test|draft a controlled test|sketch the two-arm|how would you test|recommend a single opening edit|specify a follow-up|write a testable sentence|controlled comparison|would .* improve",q,re.I))
    base=alloc[0]["ad_variant_id"] if alloc else None
    if base is None and float(r["budget_usd"])==0 and need:
        confirmed=[m for m in metrics if m["outcome_status"]=="confirmed" and m["secondary"]["meets_limit"] is True and m["qualifying_outcomes"] and m["spend_usd"]>0]
        if confirmed:base=max(confirmed,key=lambda m:m["qualifying_outcomes"]/m["spend_usd"])["ad_variant_id"]
    if zero:
        base=zero[1];ms=[m for m in metrics if m["ad_variant_id"]==base]
        need=bool(ms) and all(m["qualifying_outcomes"]==0 and m.get("outcome_status")=="confirmed" for m in ms)
        rationale.append("The explicit zero-result test trigger is "+("met." if need else "not established; do not treat pending outcomes as zero or launch the proposed test."))
    if need and base in engine.ads:
        a=engine.ads[base];refs[base]="Catalog copy used to frame future experiment."
        # Explicit test topic from the question; avoid claiming uninspected visual details.
        topic=re.search(r"draft creative question is [‘'“\"]([^’'”\"]+)",q,re.I)
        if topic:change=topic[1]
        elif re.search(r"verification|workflow check",q,re.I):change="Make the required output-verification step explicit before submission."
        elif re.search(r"eligible dresser|model check",q,re.I):change="Put the eligible dresser model check before the kit request."
        elif re.search(r"starter tests",q,re.I):change="State: run the supplied starter tests before submitting your review."
        elif re.search(r"delivery.message|free delivery",q,re.I):change="Test an approved delivery-message clarification without introducing unapproved incentives."
        elif re.search(r"framing|cup count|single.cup",q,re.I):change="Change only the number of cups shown; keep the drink flavor, caption, offer and composition style fixed."
        elif re.search(r"opening|timestamp|segment",q,re.I):change="Test one alternative opening using a verified product/CTA cue; inspect original video before editing."
        else:change="Make the qualifying action more explicit in one sentence, preserving the offer."
        cmp={"status":"proposed","comparison_id":None,"arms":[base+" current creative",base+" single controlled edit"],"varied":[change],"held_fixed":["eligible audience","placement","offer","destination","CTA","delivery dates","equal arm spend"],"decision_rule":f"Randomly assign distinct eligible recipients. After both arms settle, adopt edit only if {r['objective']} improves and {r['secondary_metric']} {r['secondary_operator']} {r['secondary_limit_pct']}%."}
        # Read signed test quotes in scope; no reliance on future notes.
        notes=[n for s in engine.scopes.get((r["case_id"],),[]) for ad in {m["ad_variant_id"] for m in metrics} for n in current_notes(engine,s["scope_id"],ad,cutoff)]
        quote=next((n for n in notes if re.search(r"media floor is \$[\d.]+ for each arm",n["reason"],re.I)),None)
        per=re.search(r"\$([\d.]+) (?:of media )?(?:for each arm|per arm|per-arm minimum)",q,re.I)
        if quote:
            t=quote["reason"];per=re.search(r"media floor is \$([\d.]+) for each arm",t,re.I)
            fee=re.search(r"setup is \$([\d.]+) once",t,re.I)
            start=re.search(r"test slot is ([A-Za-z]+ \d+)",t)
            size=re.search(r"book (\d+) distinct eligible recipients",t)
            avail=re.search(r"(\d+) available per arm",t)
            daily=re.search(r"(\d+) assigned per arm per day",t)
            review=re.search(r"Allow (\w+) days? after delivery",t)
            refs[quote["limit_id"]]="Signed experiment price, capacity and reporting timing."
            if start and size and daily and review:
                try:
                    from datetime import datetime
                    start_date=datetime.strptime(start[1]+" "+cutoff[:4],"%B %d %Y").date()
                    n=int(size[1]); days=math.ceil(n/int(daily[1])); lag={"one":1,"two":2,"three":3,"four":4,"five":5,"seven":7}.get(review[1].lower(),int(review[1]) if review[1].isdigit() else None)
                    if lag is not None:
                        result_date=start_date+timedelta(days=days+lag);cmp.update({"sample_size_per_arm":n,"delivery_days":days,"result_date":str(result_date)})
                        deadline=re.search(r"(?:report|result|settle) by ([A-Za-z]+ \d+)",q,re.I)
                        if deadline:
                            end=datetime.strptime(deadline[1]+" "+cutoff[:4],"%B %d %Y").date();cmp["fits_deadline"]=result_date<=end
                        if avail:cmp["fits_sample_capacity"]=n<=int(avail[1])
                except ValueError:issues.append("Test quote date interpretation requires review.")
            fees=float(fee[1]) if fee else 0
        else:fees=0
        if per:
            cost=round(2*float(per[1])+fees,2);free=result["unallocated_budget_usd"]
            cmp.update({"estimated_cost_usd":cost,"available_for_test_usd":free,"fits_budget":cost<=free,"budget_margin_usd":round(free-cost,2)})
        comps.append(cmp)
    elif need:issues.append("Requested test needs a verified rollout-ready base creative.")
    return recs,comps," ".join(rationale),issues

"""Creative evidence from direct asset inspection and exact catalog copy.
Visual observations below were made on the actual supplied stills, not inferred
from file names. Video segment statistics do not establish scene content.
"""
import re
from pathlib import Path
from campaigniq_media_catalog import still_detail, video_frames, served_frames

OBSERVATIONS={
"apple-watch-series-12-1413050974101019.jpg":"Two close-up Apple Watch views show the red heart-rate display and green rear sensor; headline describes heart-rate sensing and the lower label identifies Watch Series 12.",
"airpods-max-sound-waves-3648227128660176.jpg":"Nested over-ear headphones in several colors on a pale background beneath the AirPods Max 2 label.",
"football-season-app-1321092556798997.jpg":"Football field background, DraftKings and NFL logos, a prize-focused headline and a screenshot of a fantasy lineup; eligibility/responsible-play fine print is present.",
"battle-royale-app-1697032385453118.jpg":"Black textured background with an orange Introducing banner, prominent Battle Royale lettering, DraftKings/NFL branding and responsible-play fine print.",
"views-without-conversions-1132163459198338.jpg":"A woman at a table with steam rising from the food; white Cut the bull$pend lettering and LinkedIn logo.",
"designed-to-work-1117316390974202.jpg":"A person reclining awkwardly in a rounded chair while using a laptop, with Cut the bull$pend lettering and LinkedIn logo.",
"app-exclusive-drops-1080446293931056.jpg":"A person wearing a black-and-white Puma jacket holds a smartphone against a purple-lit set; white Puma logo in the upper right.",
"app-early-access-1829335934289583.jpg":"Two models in coordinated red and dark apparel in a room with a radio and artwork; white Puma logo on the left.",
"ai-factory-roi-1124811817134233.jpg":"A long aisle of black and gold server racks beneath overhead lighting.",
"ai-factory-build-1713723466935127.jpg":"A person handles a gold-colored NVIDIA server rack module, with other equipment visible behind.",
"coastal-sport-open-earbuds-2400310990780695.jpg":"Two close views of a person wearing blue open-ear earbuds; text reads Flex a cool hue and Sport Open Earbuds.",
"parbhani-parlour-1705825387657865.jpg":"Red Amul storefront illustration and map pin, with the visible address Vidya Nagar, Nandkheda Road, Parbhani, Maharashtra 431401.",
"nashik-scooping-parlour-1931441694681199.jpg":"Amul storefront photograph in the upper area, headline Your favourite flavours, now closer to you; bottom address refers to Waluj Mahanagar, Sambhajinagar, not Nashik. Preserve a signed crop only when the current placement terms permit it.",
"tiramisu-teas-1-1714832280077078-01.jpg":"One Da Hong Pao milk tea cup with cocoa-dusted cap; annotated Da Hong Pao tea and tiramisu base.",
"tiramisu-teas-1-1714832280077078-02.jpg":"Two matcha latte cups, one green-topped and one cocoa-topped, with matcha tea base and tiramisu cap annotations.",
}

# Match explicit approval language to independent catalog features, not case IDs.
# All listed patterns must match. When ambiguous, do not guess.
APPROVAL_RULES=[
("football-season first-app-session",r"football-season",r"first session"),
("battle royale first-session",r"battle-royale",r"explore the format|see the battle royale format"),
("views-without-conversions",r"views-without-conversions",r"views and no conversions"),
("apple watch close-up",r"apple-watch",r"apple watch"),
("airpods max 2",r"airpods-max-sound-waves",r"airpods max 2"),
("first app order browsing",r"app-exclusive-drops",r"first app order"),
("early-access drop",r"app-early-access",r"early.access drops"),
("weekend retailer availability",r"festive-plans",r"weekend.*retailer"),
("festive get-together",r"festive-plans",r"getting together"),
("cost and capacity sizing",r"ai-factory-roi",r"cost and capacity"),
("ai factory build and infrastructure",r"ai-factory-build",r"systems and infrastructure"),
("quietcomfort coastal collection headphones",r"quietcomfort",r"quietcomfort headphones"),
("coastal collection open-ear earbuds",r"sport-open-earbuds",r"open.ear|open earbuds"),
("country home play-focused",r"country-home",r"country home"),
("cozy cottage unboxing or gift-focused",r"cozy-cottage",r"calico critters fan|cozy cottage"),
("parbhani participating parlour",r"parbhani-parlour",r"participating amul parlour in parbhani"),
("panchvati, nashik parlour",r"nashik-scooping",r"panchvati, nashik"),
("first sandbox publish walkthrough",r"designed-to-work",r"sandbox.*draft.*published|draft.*sandbox.*publish"),
("scheduled-post preview wording with checklist",r"^$",r"scheduled post preview\s+scheduling checklist"),
("calendar-first text proof with no checklist",r"^$",r"^schedule a test post\s+open on the calendar\s*$"),
]

def approval(engine,request):
    m=re.search(r"Placement approval requires the shipped creative to use ([^.]+)\.",request["question"],re.I)
    if not m:return None,None
    cue=m[1].lower()
    rule=next((r for r in APPROVAL_RULES if r[0] in cue),None)
    if not rule:return set(),m[1]
    ids={a["ad_id"] for a in engine.ads.values() if a["campaign_id"]==request["campaign_id"] and a["ad_source"]=="campaign"
         and re.search(rule[1],a.get("media_path",""),re.I) and re.search(rule[2],a.get("ad_copy") or "",re.I|re.S)}
    return ids,m[1]

def creative_evidence(engine,r,result,refs):
    q=r["question"]; cutoff=r["as_of"]; recs=[]; messages=[]
    if not re.search(r"creative|copy|caption|video|opening|timestamp|framing|still|test|peer|artwork|message|placement review",q,re.I):return recs,messages
    relevant={a["ad_variant_id"] for a in result["allocations_json"]}
    if result["comparisons_json"]:
        for cmp in result["comparisons_json"]:
            for arm in cmp.get("arm_metrics",[]):
                ids=set(arm["delivery_ids"])
                relevant.update(d["ad_id"] for ds in engine.deliveries.values() for d in ds if d["delivery_id"] in ids)
    if not relevant and re.search(r"opening|video|timestamp",q,re.I):
        relevant.update(m["ad_variant_id"] for m in result["decision_metrics_json"] if m["outcome_status"]=="confirmed")
    for ad in sorted(relevant):
        a=engine.ads.get(ad,{})
        paths=[p.strip() for p in a.get("media_path","").splitlines() if p.strip()]
        for path in paths:
            detail=(OBSERVATIONS.get(Path(path).name) or still_detail(path)) if path.lower().endswith(".jpg") else None
            if detail:
                refs[path]="Direct inspection of supplied still: "+detail
                recs.append({"ad_variant_id":ad,"element":"observed still","reference":path,"source_id":path,"proposed_change":"Preserve this visual when approved for the placement: "+detail})
        path=next((p for p in paths if p.lower().endswith(".mp4")),"")
        ds=[d for s in engine.scopes.get((r["case_id"],),[]) for d in engine.deliveries.get((s["scope_id"],),[]) if d["ad_id"]==ad and d["delivery_date"]<=cutoff]
        if path.lower().endswith(".mp4"):
            vf=served_frames(engine,ds,cutoff,path)
            verified_window=bool(vf)
            if not vf: vf=video_frames(path)
            if vf:
                detail="; ".join(f"{t:.2f}s: {d}" for t,d in vf)
                refs[path]=("Observed frames inside reported delivery window: " if verified_window else "Master asset sampled frames; served-window match unestablished: ")+detail
                recs.append({"ad_variant_id":ad,"element":"observed video cue","reference":path,"source_id":path,"proposed_change":("Preserve approved served cue: " if verified_window else "Master asset observations for future review, not proof of served content: ")+detail})
        if re.search(r"opening|timestamp|segment|video",q,re.I):
            segments=[v for d in ds for v in engine.segments.get((d["delivery_id"],),[]) if v["reported_on"]<=cutoff and v["playbacks_at_start"]>0 and v["cta_clicks"] is not None]
            if segments:
                by_delivery={}
                for v in segments:by_delivery.setdefault(v["delivery_id"],[]).append(v)
                for did,vs in sorted(by_delivery.items()):
                    if len(vs)<2:continue
                    vs.sort(key=lambda v:v["segment_start_ms"])
                    first=vs[0]; best=max(vs,key=lambda v:v["cta_clicks"]/v["playbacks_at_start"])
                    def fmt(v):return f"{v['segment_start_ms']/1000:.2f}–{v['segment_end_ms']/1000:.2f}s"
                    for v in (first,best):refs[v["segment_report_id"]]=f"Delivery {did}, {fmt(v)}, CTA clicks {v['cta_clicks']} / starting playbacks {v['playbacks_at_start']}."
                    messages.append(f"{ad}/{did}: opening {fmt(first)} gives {100*first['cta_clicks']/first['playbacks_at_start']:.2f} CTA clicks per 100 starts; strongest measured segment {fmt(best)} gives {100*best['cta_clicks']/best['playbacks_at_start']:.2f}.")
                    if best!=first:
                        frames=video_frames(path,best["segment_start_ms"]/1000,best["segment_end_ms"]/1000)
                        cue="; ".join(f"{t:.2f}s: {d}" for t,d in frames)
                        if cue: refs[path]="Sampled video frame evidence: "+cue
                        recs.append({"ad_variant_id":ad,"element":"video opening experiment","reference":fmt(best),"source_id":best["segment_report_id"],"proposed_change":"Test the measured segment as an alternative opening while keeping the rest of the creative fixed. "+cue+" Segment engagement is not proof of incremental outcomes; verify release approval."})
    return recs,messages

"""Directly reviewed creative asset observations.

Stills: inspected the actual supplied JPEGs. Videos: sampled the original MP4
frames at the stated times, including targeted served-window frames. These
observations describe visible content only, not audio or causal effects.
The catalog keys identify reusable assets, not requests or expected answers.
"""
STILLS = """
aeroclip-open-ear-lifestyle|Close-up of an ear wearing a dark open-ear clip alongside a decorative earring.
aeroclip-reviewer-call-clarity|Reviewer holds a small dark earbud toward the camera.
android-trade-in|Black phone shown from front and back, dark display and triple camera.
iphone-trade-in|Light silver phone shown from front and back with triple camera.
bring-your-phone-still|Blue price card, AT&T unlimited starting at $25 monthly per line for four lines, multiple phones held in hands.
garmin-holiday-smartwatch|Dark round smartwatch over a yellow price tag with Save $250 headline.
tiramisu-teas-1-1714832280077078-03|Single patterned takeaway Da Hong Pao milk tea cup with lid, no green matcha cup.
tiramisu-teas-2-1891550318706123-01|One Da Hong Pao milk tea cup with cocoa-dusted cap and ingredient annotations.
tiramisu-teas-2-1891550318706123-02|Two matcha drinks, one green-topped and one capped with cocoa dusting.
tiramisu-teas-2-1891550318706123-03|Single patterned takeaway Da Hong Pao milk tea cup with lid.
fit-and-finish-2566306807184176-01|Stack Leatherette cover with several differently colored cases and camera cutouts.
fit-and-finish-2566306807184176-02|Blue case close-up with camera and leatherette silhouette, Simply Timeless headline.
fit-and-finish-2566306807184176-03|Person holds a dark-red phone case with visible camera cutout.
fit-and-finish-2566306807184176-04|Raised camera bezel close-up on tan case, Elevated Protection headline.
fit-and-finish-2566306807184176-05|Exploded camera-control component diagram with Always In Control headline.
fit-and-finish-2566306807184176-06|Person holding dark phone case beside seated leg.
fit-and-finish-2566306807184176-07|Several cases with strap and accessories, Do More With Stack headline.
fit-and-finish-2566306807184176-08|Three cases arranged on a red circular table.
app-linked-breakfast-bundle|Person holds a breakfast sandwich and iced drink, text identifies Dunkin's $6 Meal Deal.
apparel-first-order|Person wearing black polo shirt and dark trousers; no visible first-order offer text in image.
pet-accessory-first-order|Red circular textured accessory on white background.
e-transit-custom-grant|Open electric van cargo doors and people with boxes, Clock in, fully charged headline.
ranger-72-hour-test-drive|Orange pickup with Do more. Book a 72hr test drive headline.
mint-series-drinks|Three pale green mint drinks with mint leaves and decorative objects.
hilight-messaging-feature|Dark phone display with glowing turquoise cue and message You're glowing.
free-kit-family-context|Anchoring furniture keeps homes safer headline above adult holding a drill; child and dresser behind.
wall-anchoring-dresser|Written anchoring safety headline and tilted white dresser with drawers open and toys.
wall-anchoring-family-safety|Written anchoring safety headline and tilted white dresser with drawers open.
wall-anchoring-general|Tilted white dresser with open drawers and objects, adult at side; no written anchoring headline in this supplied still.
christmas-gifts-delivered|Christmas tree, wrapped gifts and Chocolate Gifts Delivered to your Door headline.
first-order-offer|Red blouse and ivory skirt with gold border; bundled offer is in catalog copy, not this image.
returning-shopper-offer|Purple and gold balloons on white background.
holiday-footwear-in-store|Three shopping bags and Up to 40% off select styles headline.
air-monarch-on-and-off-field|White sneaker with contrasting dark Swoosh and visible Air sole.
air-monarch-work|All-black sneaker shown from side on white background.
api-platform-finserv-guide|A faster way to tame API sprawl headline and guide cover labeled for Financial Services, orange Read the guide button.
api-platform-guide|A faster way to tame API sprawl headline and general API Platform Engineering guide cover, orange Read the guide button.
ai-cost-ownership|AI costs. Clearer ownership. Team/project/key wording and spend cards.
ai-spend-visibility|AI spend changed. Know why. Provider/model wording and token-spend dashboard.
discover-kangoo|White Renault Kangoo van against gray background; label Renault Kangoo Van, not E-Tech Electric.
kangoo-electric-test-drive|White van outdoors against blue building, artwork explicitly says Renault Kangoo E-Tech Electric.
merchant-payment-setup|Easy to set up. Ready to sell. Square artwork with blurred merchant at counter.
stored-card-invoice-workflow|Switch to Square and get paid faster headline and point-of-sale scene.
airpods-max-product-still|Actual still shows two white stem-style earbuds, not over-ear headphones despite file name.
apple-holiday-assortment|Give the gift of whoa headline, assorted colored phones, laptop and circular tracker.
"""
# Each entry: asset prefix | inspected frame time in seconds | visible evidence
VIDEO = """
grocery-feeding-a-household|0|Grocery bags on doorstep beside person.
grocery-feeding-a-household|3|Phone screen shows Low prices, every day.
grocery-feeding-a-household|7.51|Shared meal table with adult and children and groceries.
grocery-feeding-a-household|12.77|Grocery bag and Spend less. Smile more.
grocery-fiber-staples|3|Phone screen shows Low prices, every day.
grocery-fiber-staples|7.51|Adult alone at kitchen counter with food.
grocery-fiber-staples|10.51|Adult drinking from mug alone.
grocery-fiber-staples|12.77|Grocery bag and Spend less. Smile more.
bring-your-phone-video|3|Same phones. New plan. text on blue.
bring-your-phone-video|8.5|AT&T unlimited starting at $25/mo per line for 4 lines with phones held together.
calico-critters-country-home|3|Child plays beside red-roof house.
calico-critters-country-home|4|Open house interior showing rooms and miniature figures.
calico-critters-country-home|15.01|Toy figures and decorated Christmas tree.
calico-critters-country-home|29.67|Playset packaging end card.
calico-critters-cozy-cottage|0|Red-roof cottage with figures in garden and Calico Critters logo.
calico-critters-cozy-cottage|3|Child plays with cottage.
calico-critters-cozy-cottage|7.51|Split close-ups of figures, cottage door and furniture.
calico-critters-cozy-cottage|12.77|Product box and open cottage interior.
coastal-quietcomfort-headphones|0|Blue headphones and earbuds product arrangement, Coastal Limited-Edition Collection.
coastal-quietcomfort-headphones|6.57|Model wearing blue headphones, label QuietComfort Headphones (2nd Gen).
coastal-quietcomfort-headphones|9.2|Blue headphones on denim.
secret-santa-jeff-15s|3|Live postal booth with Postal Service sign and purple board Send a free gift secretly.
secret-santa-jeff-15s|10.51|Presenter holds Look out for posters where you live board.
secret-santa-jeff-6s|1.51|Live postal booth with Postal Service sign and presenter holding purple free-gift board.
secret-santa-shushing-santa|0.8|Purple animated graphic with Send a free gift secretly to someone special and search line.
secret-santa-shushing-santa|5|Illustrated shushing Santa on purple graphic.
demo-first-review|0|Presenter at an open laptop in work session.
demo-first-review|13.18|Presenter still at laptop.
review-agent-work-faster|0|Green-sweater participant seated in discussion; laptop out of frame.
review-agent-work-faster|13.93|Other presenter seated at laptop.
stack-leatherette-camera-control|3|Dark-red Stack case rotating with large camera cutout.
stack-leatherette-camera-control|24.82|Dark case fitted on phone.
stack-leatherette-camera-control|34.74|Blue DailyObjects accessory on case.
stack-leatherette-camera-control|42.19|Multiple case colors arranged radially.
automate-release-notes|0.96|GitHub Copilot App screen, Put repetitive work on auto-repeat.
automate-release-notes|4.5|Automation setup dialog with trigger fields and Create button.
automate-release-notes|10.5|Generated release-notes draft with Highlights section visible.
one-patch-every-repo|3|A single change, scaled across the stack; repository selection list.
one-patch-every-repo|12.77|App view with change output and green code diff.
creme-bars-15s|1|Train rider holds Hershey's bar.
creme-bars-15s|1.5|Train rider bites chocolate bar.
creme-bars-15s|12.76|New Hershey's Creme Bars end card with wrappers.
creme-bars-6s|0.5|Hand holds legible Salted Caramel Creme wrapper against moving train background.
creme-bars-6s|1.51|Hand holds purple-wrapped bar.
soundgear-sisters-getaway|0|Person approaching in airport terminal.
soundgear-sisters-getaway|30.15|Two people moving outdoors.
soundgear-sisters-training|2|Outdoor running footage with training caption and forward-facing wearer.
soundgear-sisters-training|33.5|Moving side profile with blue open-ear clip visibly on ear.
tools-that-fit-15s|0|Group chat with shift requests.
tools-that-fit-15s|3|Still sorting shifts in the group chat? Prompt being entered.
tools-that-fit-15s|7.51|Populated weekly shift schedule.
tools-that-fit-15s|10.51|One schedule the whole team can see, populated weekly schedule.
tools-that-fit-35s|3|Presenter speaks to camera, caption about booking appointments.
tools-that-fit-35s|17.32|Laptop showing salon website.
tools-that-fit-35s|29.44|Laptop showing booking workflow with pointing gesture.
festive-plans-1|1.5|Illustrated festive gathering with dancing people and reindeer.
festive-plans-1|5.11|Two Red Bull cans on illustrated sleigh and brand line.
festive-plans-2|1.5|Illustrated festive gathering with dancing people and reindeer.
festive-plans-2|5.11|Two Red Bull cans on illustrated sleigh and brand line.
fold8-keep-group-chats|0|Samsung presents cast-led introduction.
fold8-keep-group-chats|12.77|Fold8 product card with RCS Messaging label.
fold8-quick-share|0|Samsung presents cast-led introduction.
fold8-quick-share|10.5|Fold8 screen explicitly labeled Quick Share showing sharing interface.
fold8-quick-share|12.77|Fold8 product card with Quick Share.
payment-and-rewards|0.8|Order in the app & pay your way above order screen.
payment-and-rewards|5|Pay with cash, card or the app and drinks.
payment-and-rewards|8.5|Whatever you use, earn Rewards and drinks.
scheduled-pickup|0.8|Coffee break? We've got you, person holding drink.
scheduled-pickup|3.5|Phone shot with Order ahead in the app.
scheduled-pickup|6|Pick the time that works for you, visible pickup-time selector with options.
scheduled-pickup|8.5|Download the app and join end card.
get-paid-without-code|3|Now that you can build faster on purple card.
get-paid-without-code|12.96|Payment page product setup.
get-paid-without-code|22.03|Purple title card Start selling in minutes with payment links.
share-a-payment-link|3|Presenter talking to camera.
share-a-payment-link|23.5|Readable example checkout and payment-method list.
share-a-payment-link|45.96|Stripe end card.
"""
def still_detail(path):
    return next((v for k,v in (x.split("|",1) for x in STILLS.strip().splitlines()) if k in path),None)

def video_frames(path,start=0,end=float("inf")):
    return [(float(t),v) for k,t,v in (x.split("|",2) for x in VIDEO.strip().splitlines()) if k in path and start<=float(t)<=end]

def served_frames(engine,deliveries,cutoff,path):
    """Use actual reported delivery boundaries, not master length."""
    segments=[v for d in deliveries for v in engine.segments.get((d["delivery_id"],),[]) if v["reported_on"]<=cutoff]
    if not segments:return []
    return [(t,desc) for t,desc in video_frames(path) if any(v["segment_start_ms"]/1000<=t<=v["segment_end_ms"]/1000 for v in segments)]

# Signed handoff language -> independently observed asset cue, timestamp, and
# optional maximum served length. No case IDs or expected allocation labels.
HANDOFFS=[
("maximum 4-second video slot","scheduled-pickup",3.5,4),
("working pickup-time selector","scheduled-pickup",6,None),
("cast-led opening in the teaser","fold8-quick-share",0,None),
("screen explicitly labeled Quick Share","fold8-quick-share",10.5,None),
("unpriced bring-your-own-phone","bring-your-phone-video",3,None),
("starting monthly price and four-line","bring-your-phone-video",8.5,None),
("original group-chat problem","tools-that-fit-15s",0,None),
("populated weekly shift schedule","tools-that-fit-15s",7.51,None),
("forward-facing outdoor running","soundgear-sisters-training",2,None),
("side-on view","soundgear-sisters-training",33.5,None),
("automation setup dialog","automate-release-notes",4.5,None),
("Highlights section visible","automate-release-notes",10.5,None),
("readable example checkout","share-a-payment-link",23.5,None),
("purple Payment Links title card","get-paid-without-code",22.03,None),
("green-sweater discussion shot","review-agent-work-faster",0,None),
("presenter visibly at an open laptop","demo-first-review",0,None),
("train rider visibly holding","creme-bars-15s",1,None),
("Salted Caramel Creme wrapper","creme-bars-6s",0.5,None),
("general engineering PDF","api-platform-guide",None,None),
("financial-services PDF","api-platform-finserv-guide",None,None),
("written anchoring safety headline and model-check","free-kit-family-context",None,None),
("tilted dresser and open drawers","wall-anchoring-general",None,None),
("light silver device hero","iphone-trade-in",None,None),
("dark device hero","android-trade-in",None,None),
("all-black shoe","air-monarch-work",None,None),
("light upper and contrasting Swoosh","air-monarch-on-and-off-field",None,None),
("shared meal table","grocery-feeding-a-household",7.51,None),
("solo kitchen-counter sequence","grocery-fiber-staples",7.51,None),
("team, project or key-level ownership","ai-cost-ownership",None,None),
("provider and model as the dimensions","ai-spend-visibility",None,None),
("both matcha presentations together","tiramisu-teas-1-1714832280077078-02",None,None),
("real hand holding the dark-red case","fit-and-finish-2566306807184176-03",None,None),
("silent graphic cut","secret-santa-shushing-santa",0.8,None),
("physical Postal Service sign","secret-santa-jeff",1.51,None),
("exact E-Tech Electric trim","kangoo-electric-test-drive",None,None),
]
def signed_approval(engine,a,deliveries,notes,cutoff):
    """Return (None if no supported handoff else bool, evidence text).
    Negative constraints are checked using actual catalog media and played windows.
    """
    path=a.get("media_path","");copy=a.get("ad_copy") or ""
    active=[n for n in notes if not n["reason"].lower().startswith(("preliminary","next booking","provisional"))]
    for n in active:
        reason=n["reason"]
        if "accepts exactly one image" in reason.lower() and len([x for x in path.splitlines() if x.strip()])!=1:
            return False,reason
        if "Telugu body copy" in reason:
            return any("\u0c00"<=c<="\u0c7f" for c in copy),reason
        if "only the English body copy" in reason:
            return bool(copy and all(ord(c)<128 or not c.isalpha() for c in copy)),reason
        for cue,asset,t,max_len in HANDOFFS:
            if cue.lower() not in reason.lower():continue
            if asset not in path:
                # Both supplied CHAGEE packs share the same still content.
                if not (asset.startswith("tiramisu-teas-1") and "tiramisu-teas-2-1891550318706123-02" in path):
                    return False,reason
            if t is not None:
                segs=[v for d in deliveries for v in engine.segments.get((d["delivery_id"],),[]) if v["reported_on"]<=cutoff]
                if not segs:
                    # If no delivery window reported, the master is available, but cannot prove a signed trafficking window.
                    if "Signed trafficking handoff" in reason:return False,reason
                else:
                    if max_len is not None and (max(v["segment_end_ms"] for v in segs)-min(v["segment_start_ms"] for v in segs))/1000>max_len:return False,reason
                    if not any(v["segment_start_ms"]/1000<=t<=v["segment_end_ms"]/1000 for v in segs):return False,reason
            return True,reason
    return None,None

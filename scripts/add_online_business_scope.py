"""Append new online business and creator-operation tools (OP-768 onward)."""
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/"data/source/Commercial_Portfolio_All_Entries.csv"
DEST = ROOT/"data/extensions/2026-12-29-online-business-content-plugins.csv"
# These are specific, buildable or distributable tools. Existing broad products
# and monetisation methods are cited separately in the coverage register.
ITEMS = [
 (768,"Content editorial calendar and production manager","Digital products","Creative production",5,30,"Independent creators and agencies","Plan briefs, channels, due dates, drafts, approvals and publication evidence."),
 (769,"Creator content rights and licence inventory","Digital products","Creative production",5,30,"Creators and studios","Track ownership, permissions, source assets and usage restrictions before publishing."),
 (770,"Video publishing and channel performance analysis templates","Digital products","Creative production",10,40,"Video creators","Capture titles, publication dates, owned analytics and experiment results; no engagement guarantees."),
 (771,"Podcast production and episode asset workflow pack","Digital products","Creative audio",5,30,"Podcast producers","Track episode briefs, recording assets, edit status, rights and distribution."),
 (772,"Newsletter editorial and subscriber operations toolkit","Digital products","Small business productivity",10,40,"Newsletter publishers","Plan issues, permission-based audience records, sponsor slots and conversion experiments."),
 (773,"Affiliate link and disclosure management toolkit","Digital products","Small business productivity",5,30,"Affiliate publishers","Record approved links, disclosure review, dated offers, commission evidence and expiry."),
 (774,"Creator sponsorship and campaign deliverables manager","Business technology","Small business productivity",10,50,"Creators and agencies","Track sponsor briefs, contracts, review dates, deliverables, payments and evidence."),
 (775,"Digital product SKU and fulfilment workflow register","Business technology","Small business productivity",10,50,"Digital product merchants","Track versions, licence terms, delivery checks, refunds and support records."),
 (776,"Advertising and creator revenue reconciliation dashboard","Business technology","Financial administration and research",10,40,"Publishers and creators","Reconcile user-supplied platform statements, sponsorship, affiliate and product income without double-counting."),
 (777,"Search and evergreen content brief templates","Digital products","Creative production",5,30,"Content teams and publishers","Define intended audience, evidence, original value, metadata and update cadence."),
 (778,"Permission-based email campaign operations toolkit","Digital products","Small business productivity",10,50,"Online merchants","Plan opt-in audience campaigns, content approvals, unsubscribe and experiment tracking; no unsolicited messaging."),
 (779,"Online community and membership operations manager","Business technology","Small business productivity",10,50,"Community operators","Track membership offers, renewal dates, moderation, support and subscriber retention."),
 (780,"Subscription and micro-SaaS unit economics model","Business technology","Financial administration and research",10,50,"Software founders","Model user-entered recurring revenue, churn, support and costs; scenario only."),
 (781,"Online course production and licensing manager","Digital products","Education",10,50,"Educators and course creators","Plan curricula, assets, review, licensing, update cycles and completion evidence."),
 (782,"Print-on-demand supplier and design SKU manager","Commerce","Commerce and marketplaces",10,50,"Original-design merchants","Track design ownership, supplier quotes, samples, fulfilment and returns."),
 (783,"Supplier-fulfilled ecommerce operations toolkit","Commerce","Commerce and marketplaces",10,50,"Online retailers","Track supplier approval, listings, shipping checks, returns and margin assumptions."),
 (784,"Plugin starter kit for content management systems","Software","Developer tools",10,60,"Independent developers","Build an original isolated CMS plugin template with explicit permissions and tests."),
 (785,"Browser extension starter and permission review kit","Software","Developer tools",10,50,"Web developers","Build local-only minimal extension examples and permission review checklist; no surveillance."),
 (786,"Plugin release, compatibility and licence management toolkit","Software","Developer tools",10,50,"Plugin developers","Track platform support, dependency versions, security review, upgrade and licensing evidence."),
 (787,"Website monetisation and conversion experiment tracker","Digital products","Small business productivity",10,40,"Website owners","Record hypotheses, consent and exposure, conversion metrics, test dates and measured outcomes."),
 (788,"Domain name and website asset register","Business technology","Small business productivity",5,30,"Website operators","Record ownership, renewal dates, hosting dependencies and dated operating costs."),
 (789,"Digital royalty and licensing income statement tracker","Business technology","Financial administration and research",10,50,"Creators and IP owners","Reconcile source statements, licences, royalty periods, charges and actual receipts."),
 (790,"Digital agency service catalogue and delivery pack","Digital products","Professional administration",10,50,"Service providers","Define offer scope, quote, acceptance, delivery evidence, support and change control."),
 (791,"Online business operating procedures and delegation library","Digital products","Small business productivity",15,60,"Founders and operators","Maintain task ownership, repeatable SOPs, quality checks, exception handling and handoffs."),
 (792,"Online product validation and launch experiment manager","Digital products","Small business productivity",10,40,"Founders and creators","Capture customer interviews, prototype trials, pricing hypotheses, conversion and decision evidence."),
 (793,"Digital asset licensing and commercial rights review pack","Digital products","Professional administration",10,50,"Asset creators and distributors","Record ownership, license grant, attribution, restrictions and review needs; not a legal contract."),
 (794,"Searchable product documentation and support knowledge-base kit","Software","Developer tools",10,50,"Online software sellers","Supply a static local documentation starter and support triage template."),
 (795,"Local content repurposing and publishing checklist pack","Digital products","Creative production",5,30,"Creators and marketers","Plan authorised original source material into channel-specific briefs and review rights and accuracy."),
]

def build():
    with SOURCE.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f); fields=reader.fieldnames; rows=list(reader)
    assert len(rows)==921
    output=[]
    for idx,(n,title,division,segment,low,high,customers,scope) in enumerate(ITEMS,1):
        row={k:"" for k in fields}
        row.update({
          "Order":str(946+idx),"Entry / product / service":title,"Record type":"Opportunity / component",
          "Opportunity ID or reference":f"OP-{n}","Price low (£)":str(low),"Price high (£)":str(high),
          "Billing unit / model":"per toolkit / licence","Development estimate":"1–5 days (software qualification may require longer)",
          "Launch estimate":"3–14 days after validation","Adoption scenario after launch":"3–18 months (unvalidated scenario)",
          "Launch phase":"W3 Standalone software" if division=="Software" else "W1 Digital products",
          "Division / field":division,"Origin / canonical owner":"Passive Incomes — new original product",
          "Commercial status":"Not started","Readiness / evidence":"New opportunity; readiness not established",
          "Target customers":customers,"Market segment":segment,"Market opportunity / scope":scope,
          "Pros / advantages":"Reusable assets; low digital replication cost; potential licence or service extension",
          "Cons / risks":"Competitive alternatives; platform changes; uncertain audience demand; ongoing content, support or compliance effort",
          "Competitive alternatives":"Template libraries, creator platforms, SaaS and open-source tools; specific competitors not researched",
          "Market cap":"N/A — no listed equity","Product-specific market size":"Not researched; see sizing inputs",
          "Market sizing input status":"Missing assumptions","Sector evidence IDs":"",
          "First revenue route":"First purchase at launch",
          "Market validation action":"Test with intended users; verify platform and rights constraints; measure workflow usability and willingness to pay",
          "Next action":"Define minimum standalone scope; build original demonstration; test and qualify",
          "Release gate / requirements":"Functional accuracy, original rights, security/privacy, platform terms where applicable, customer demand and delivery validation",
          "Source entry ID":f"SRC-EXT-ONLINE-20261229-{idx:03}",
          "Original discussion / provenance":"2026-12-29 user-directed expansion: online businesses, passive income, content creation, plugins and management",
          "Trace resolution":"New granular opportunity",
        })
        output.append(row)
    with DEST.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(output)
    print(f"{len(output)} new online business entries: OP-{ITEMS[0][0]}–OP-{ITEMS[-1][0]}")

if __name__=="__main__":
    build()

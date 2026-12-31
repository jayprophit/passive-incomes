#!/usr/bin/env python3
"""Deterministic content/structure audit and concise product-facing start guides.
Audits actual registered artifacts; does not infer AI authorship, legal rights or sales.
"""
from __future__ import annotations
import ast,csv,hashlib,html.parser,io,json,re,zipfile
from collections import Counter
from pathlib import Path,PurePosixPath
from xml.etree import ElementTree as ET
from design020.package import DEFINITIONS as HARBOUR
from staybook.catalogue import SPECS as STAYBOOK
from sitedesk.sheets import SHEETS as DESK, BUNDLE as DESK_BUNDLE
from build_quality_delivery import ROOT,NOTES,EXAMPLES,BUNDLES,read_registry,artifact
NS={"s":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
HYPE=re.compile(r"\b(game.chang(?:er|ing)|revolutioni[sz]\w+|cutting.edge|seamless\w*|unlock the power|world.class|unparalleled|guaranteed|production.ready|fully compliant|certified|risk.free)\b",re.I)
class HTML(html.parser.HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.ids=[];self.labels=[];self.lang=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if tag=="label" and "for" in a:self.labels.append(a["for"])
        if tag=="html":self.lang=bool(a.get("lang"))
MISC={
'OP-275':('Choose a profile, check dimensions.json, then open the matching DXF in millimetres or editable SVG. Cut-path files have no filled areas. Confirm physical material, kerf and machine settings separately.','Compare the three nominal 100–140 mm profile widths and inspect every closed path before choosing a sample.'),
'OP-287':('Open contact-sheet.png; choose a theme. Import individual PNGs into your engine or edit the SVGs. Open demo/project.godot in Godot 4.8 for the sample scene.','The demo has three buttons with distinct normal, hover and pressed textures; the test exercises one signal per theme.'),
'OP-299':('Open standalone.html in a modern browser, or run python server.py --port 8768 in the extracted folder using Python 3.10+ and open http://127.0.0.1:8768. Stop with Ctrl+C. Browser file storage may depend on browser settings.','The synthetic 4 m × 3 m room with 10% waste and 2 m² per pack produces 13.2 m² required and 7 whole packs.'),
'OP-443':("Extract the bundle and follow your Linux LV2 host's plugin-path instructions. Select FieldContour (urn:fieldlab:contour:1), keep monitoring level low and adjust Drive, Wet mix and Output level. Use build.py output-dir to rebuild on Linux.",'Start with the Gentle setting from settings.json; the dry mix at level 1 preserves finite input samples, and level 0 mutes output.'),

'OP-126':('Open standalone.html in a modern browser; for the SQLite archive, use Python 3.10+ and run python server.py --port 8766, then visit http://127.0.0.1:8766. Stop with Ctrl+C. Example inputs are fictional.', 'Try the included example: demand 180 kWh and generation 129.6 kWh over 30 days. Edit one load and recalculate; save, reload or export to CSV.'),
'OP-259':('Choose a design and paper size; print the matching PDF at actual size when the printer supports it. Edit the SVG or inspect the raster previews before printing. Generate via python generate.py output with Inkscape, Poppler and Pillow.', 'Compare the three previews and the A4/A3 sizes. The A4 raster is 2480 × 3508 pixels; use the PDF for vector print output.'),
'OP-446':('Install Python 3.10+ plus FFmpeg/FFprobe on PATH (with H.264 and VP9 encoders), run python server.py --port 8767 and open http://127.0.0.1:8767 in a modern browser. Import a file you may edit; select seconds and export format. Stop with Ctrl+C.', 'Try a permitted short clip and a 0.5 to 2.0 second trim. Export MP4 or WebM, download and replay the generated file. The app stores the latest export for each project.'),

'OP-096':('Open [Plotmarks.pdf](Plotmarks.pdf) and check the 50 mm line at actual size. Extract the ZIP and open `index.html` to edit the names and download a labelled SVG.','For a blank drawing, import `profiles/tag.dxf` in millimetres. Check for a 90 × 34 mm tag and one 6 mm hole. Inspect font fit and material allowances before use.'),
'OP-105':('Open [Paper-Bridge-Lab.pdf](Paper-Bridge-Lab.pdf) for the investigation, worksheet and answers. Extract the ZIP and open `index.html` for the recorder.','Choose Try sample results. The three mean drops should be 25.0, 10.0 and 6.0 mm. Clear trials before measuring your own bridges. Save a project file to resume later.'),
'OP-248':('Review dimensions.json and footprint drawings; open STEP for solid geometry or import STL into compatible software. Regenerate with python generate.py robotics output.','Native STEP re-import, nominal dimensions, hole-volume checks and closed STL edge checks. No physical print, fit, motor mounting, load, vibration or electrical qualification.'),
'OP-249':('Review dimensions.json, choose desk or window size and inspect the STEP and STL geometry. Regenerate with python generate.py nursery output.','Native STEP re-import, drain-hole volume and nominal clearance checks, no CAD overlap and closed STL edge checks. No physical watertightness, plant-growth, food-contact or material suitability testing.'),
'OP-285':('Open the editable Blender files or import the GLBs. Inspect the PNG previews and characters.json. The Scan clip animates the head and both shoulders.','Native Blender GLB re-import and Godot 4.8 scene import/playback passed, including observed motion on three pivots. Rigid articulated hierarchy, not skinned or humanoid-retargeted; other engines and devices untested.'),

'OP-245':('Review dimensions.json and the SVG drawings, open STEP solids or STL meshes. Recreate with generate.py and CadQuery.','Native STEP re-import and volume/bounds, no nominal assembly overlap and closed STL edge checks. No physical print, fit, heat, ingress or electrical qualification.'),
'OP-398':('Open field-lab-divider.kicad_pcb in KiCad; compare schematic.svg, netlist.json and bom.csv; inspect the Gerber and drill exports.','KiCad 10 native DRC reports zero errors, warnings and unconnected items under its configured rules; conceptual SVG schematic, no editable KiCad schematic or schematic parity. Not fabricated or powered; educational only.'),
'OP-286':('Open rain-court.blend or import individual GLB modules. Use rain-court-preview.png as a visual reference and modules.json for module metadata.','Native Blender and Godot 4.8 GLB scene imports passed for seven files; other engines, collision, materials, navigation and device performance unverified.'),
'OP-459':('Use materials.json and map suffixes to assign base colour, roughness, normal and metalness to each material. Normals use OpenGL +Y.','Twelve PNG maps decoded, dimensions and procedural periodicity checked. Not measured photogrammetry; renderer/material appearance and target-device performance unverified.'),
'OP-471':('Run python3 server.py (Windows: py -3 server.py) and open http://127.0.0.1:8080. Upload an eligible WAV and inspect or export the report. Run python3 test_server.py to verify.','Eight synthetic real HTTP tests exercise measurement, persistence, duplicate prevention, CSV, deletion and input/loopback/origin validation; no raw audio kept in database. Single local user; browser, remote deployment and other OS/device qualification outstanding.'),

'OP-244':('Choose square (40×40), double (80×40) or large (80×80) tray; review dimensions.json and drawing, then open STEP or import STL into a compatible slicer. Modify generate.py in CadQuery.','Native STEP solid, bounding box and volume checks plus closed STL edge checks. No physical printing or fit testing; do not use for food, load-bearing, electrical or safety-critical purposes.'),
'OP-272':('Open SVG in an editor or use the corresponding 1600×1000 PNG. Reflection angles are measured from the normal; vector addition uses head-to-tail construction; the waveform shows wavelength and amplitude.','Native Inkscape renders and PNG decode; visual inspection. Conceptual diagrams, not photographs or accredited instructional content.'),
'OP-448':('Use MP4 or WebM on a compatible editor; use generate.py with the motion subcommand and edit its THEMES definition to change colours. The JSON records the rendered palette.','Native FFmpeg full decode, dimensions, frame count, silence and frame-difference tests. Specific editor compatibility and continuous looping behaviour remain unverified.'),
'OP-453':('Open project.godot in Godot 4; select the example scene, enable Field Scene Inventory if necessary, and click Inspect edited scene in its dock. To integrate, copy addons/field_inventory into your project and enable it under Project Settings > Plugins.','Native Godot 4.8 headless core test and editor activation passed. GUI button interaction, other Godot versions, Unity, Unreal and device compatibility not verified. Counts vertex entries per mesh instance, not draw calls, GPU memory or rendered triangles.'),

"OP-006":("Define a task in `PROMPT-INPUTS.md`, then choose one of the twelve prompts under `prompts/`.","Use one prompt against a synthetic task and compare the answer to your actual scope and evidence. Prompts do not authorise execution."),
"OP-007":("Open `workflow.json` and review `CHECKLIST.md` before running the included `gate.py` example.","Use `evidence-record.json` and `HANDOFF.md` to record a real bounded review; the example is not an autonomous production system."),
"OP-012":("Choose an editable profile in `profiles/` and adapt `TASK.json` to your permitted roles.","Run the included `validate.py` using the package instructions. Role declarations are not proof that agents ran."),
"OP-013":("Open or print `worksheets.html`. Keep `answer-key.html` separate until the learner has attempted all twelve problems.","Compare the learner's answers with the key and discuss working. Informal practice, not accredited assessment."),
"OP-014":("Read `guide.html` or the editable `guide.md`, then use `experiment-worksheet.csv` to plan one small digital-product test.","Write one measurable hypothesis before collecting data; no revenue or customer demand is assumed."),
"OP-015":("Choose one document, such as `project-brief.md` or `quote-scope.md`, and record follow-ups in `actions.csv`.","Replace every placeholder with verified facts. Templates are not contracts or regulatory certification."),
"OP-016":("Import `sample-data.csv` into a private workbook and follow `reference.md`.","Compare the results with `examples.json`. The native Excel execution of these examples remains unqualified."),
"OP-017":("Inspect dimensions in `dimensions.json` or edit `cable-organiser.scad`; import the supplied STL/3MF into a supported slicer.","Check dimensions, tolerances, material and real fit before printing. The original geometry was tested; no manufacture is claimed."),
"OP-018":("Run the included Python task-summariser on `examples/tasks.json` and run its tests from the package README.","The starter is a local, narrow project example, not a deployed service."),
"OP-019":("Follow `workflow.md` in a disposable local Git repository; record the review in `review-record.csv`.","Never rehearse on a valuable production branch. The basic Git sequence was executed on a temporary test repository."),
"OP-090":("Extract the folder and open `START-HERE.md`, then copy the Markdown templates into your working vault.","Link a synthetic project, decision and source. No actual Obsidian plugin integration is implied."),
"OP-091":("Open `planner.html` in a browser and print or save it locally.","The template contains seven days and a review block; nothing is sent or stored by the page."),
"OP-092":("Open `index.html` locally and edit the original demo content and links.","Check preview navigation and test target viewport, keyboard and accessibility before real deployment; no checkout is included."),
"OP-094":("Open `demo.html` and review the standalone `styles.css` components.","Try the sample form and disclosure. Input preview was tested as text in hosted Chrome; full accessibility compatibility is not claimed."),
"OP-095":("Open `preview.html` to inspect the twelve original icons in `icons/`.","Use individual SVG source files and verify the chosen embedding context and accessibility labels."),
"OP-097":("Record one synthetic requirement in `requirements.csv` and trace a test in `test-results.csv`.","Use the design revision/failure records for actual observed evidence; blank templates are not engineering acceptance."),
"OP-098":("Run `python3 inventory.py PATH` against a disposable directory and inspect the output.","Compare the reported checksums with known files; keep confidential directories outside the input scope."),
"OP-744":("Populate a private copy of `trades.csv` in date order and run `python3 ledger.py trades.csv`.","The included tests exercise transaction summaries. Corporate-action evidence does not establish tax basis or investment advice."),
"OP-768":("Use the same Content_ID in `editorial-calendar.csv`, `asset-register.csv` and `performance.csv`.","Use `brief.md` and `publish-checklist.md` for one synthetic content item. No publishing, tracking, rights clearance or actual audience result."),
"OP-773":("Track a synthetic programme in `offers.csv`, then link it in `links.csv` and `commissions.csv`.","Review disclosures and actual offers independently. The toolkit does not join programmes or create outbound affiliate links."),
"OP-784":("Run `python host.py example.txt article.html --plugin tidy` in the extracted package.","Open the generated article and run the included unit tests. This is the included local host only; not a WordPress or third-party CMS plugin."),
"OP-785":("Extract the folder and review `manifest.json` before using a supported extension-development environment.","Run `node test.cjs` for the checklist model. Native browser installation, permission review and extension-store acceptance remain open."),
"OP-786":("Enter one candidate version in `release-manifest.json` and fill `compatibility.csv` with observed tests.","Verify dependencies and rights against the actual host. The blank manifest cannot authorise or prove a release."),
"OP-794":("Open `index.html` locally and try a search, then adapt the included documentation content.","The search model and browser interaction have smoke-test evidence. Check actual documentation scope, accessibility and deployment separately."),
"OP-795":("Run `python repurpose.py example.txt draft.json --max-chars 120` using the provided original sample.","Inspect the excerpt and outline; approval remains pending. Use only text you own or are authorised to transform; no automatic publication."),
"OP-043":("Extract the ZIP, then run `start.sh` (macOS/Linux) or `start.bat` (Windows) in `app/`, or run `python3 server.py`; open http://127.0.0.1:8081 and add a client, invoice and payment.","Database-layer tests pass (2). The prototype is local-first with no auth/TLS; browser/HTTP routes, e-invoicing compliance and checkout remain unqualified."),
"OP-045":("Extract the ZIP, then run `start.sh` (macOS/Linux) or `start.bat` (Windows) in `app/`, or run `python3 server.py`; open http://127.0.0.1:8080 and add workers, training, assets, mileage or a site diary entry.","Database-layer tests pass (2). The prototype is local-first with no auth/TLS; browser/HTTP routes, native packaging and commercial gates remain outstanding."),
"OP-052":("Extract the ZIP and open `demo.html` in a modern browser; tap Play A minor pad or play the delay example at moderate volume.","Web Audio API prototypes only; not native VST/AU/AAX plugins and not auditioned or browser-tested in this environment."),
"OP-100":("Extract the ZIP and open `preview.html` to inspect sprites, tiles, backgrounds and UI; reuse individual SVG files in your game or design tool.","Original SVG starter assets; not tested in a game engine. Review tile seams, scale, animation support and performance."),
"OP-142":("Extract the ZIP and open `html/title_card.html` or `svg_loops/loop_pulse.svg` in a modern browser; use `storyboard.md` to plan a clip.","Animated SVG/CSS templates only; no encoded MP4/WebM is included because this environment has no video encoder. Browser support varies."),
"OP-251":("Extract the ZIP and read `README.md`; inspect STL in a slicer or DXF in CAD/laser software, and check dimensions before fabrication.","STL/DXF/SVG structural checks passed; not tested in CAD, slicer, printer or CNC and not certified or load-tested."),
"OP-270":("Extract the ZIP and open `preview.html`; inspect the SVG icons/backgrounds and PNG stock backgrounds, then verify colour contrast and context.","Original generated visual assets; review aesthetics, accessibility and brand fit. No third-party IP."),
"OP-438":("Extract the ZIP and audition the WAV SFX and loops in an audio player or DAW; check levels, loop seams and suitability.","Original synthesized WAV assets; not auditioned, mastered or loudness-normalised. No Poietek or third-party samples."),
"OP-796":("Extract the ZIP and read START_HERE.md; copy templates/agreement_template.md to a private folder, replace every [PLACEHOLDER] and get qualified legal review before use.","General starter template, not legal advice. Original drafting and structure checks only; jurisdiction-specific legal review and customer validation remain outstanding."),
"OP-797":("Extract the ZIP and read START_HERE.md; copy the NDA template, choose mutual or one-way use and complete every [PLACEHOLDER]. Have a qualified adviser review before signature.","General starter template, not legal advice. Original drafting and structure checks only; enforceability depends on jurisdiction and facts."),
"OP-798":("Extract the ZIP and read START_HERE.md; copy the website contract and summary sheet, fill in pages, milestones, revisions, hosting and handover terms, and obtain legal review.","General starter template, not legal advice. Original drafting and structure checks only; consumer, IP, data and jurisdiction terms need qualified review."),
"OP-799":("Extract the ZIP and read START_HERE.md; copy the subcontractor agreement/SOW, complete site scope, rates, insurance and sign-off details, and have a construction-law/safety adviser review it.","General starter template, not legal advice or safety certification. Original drafting and structure checks only; insurance, site-safety and legal review remain outstanding."),
"OP-800":("Extract the ZIP and read START_HERE.md; copy the licensing template and complete asset, scope, territory, term, fees and restrictions. Get qualified legal and tax review.","General starter template, not legal advice. Original drafting and structure checks only; third-party rights and tax treatment must be verified."),
"OP-801":("Extract the ZIP and read START_HERE.md; adapt the privacy, terms and refund templates to your actual data flows, tools and selling process, then obtain legal/privacy review.","General starter templates, not legal advice or compliance certification. Data mapping, statutory rights and jurisdiction review remain outstanding."),
"OP-802":("Extract the ZIP and read START_HERE.md; copy the proposal, quote worksheet and scope-change note, replace placeholders with real scope/prices and test with a client.","Original template pack; no guarantee of sales or outcomes. Review pricing, tax and contract terms before use."),
"OP-803":("Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py; open http://127.0.0.1:8082, add a client and service, then create a booking.","Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, reminders, payments and native packaging remain outstanding."),
"OP-804":("Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py; open http://127.0.0.1:8083, add staff, then add and review expense claims.","Database-layer tests pass (2). Local-first prototype without auth/TLS; receipt attachments, accounting/tax integrations and browser/HTTP tests remain outstanding."),
"OP-805":("Extract the ZIP and open preview.html; reuse SVG illustrations/backgrounds in your design tool or browser and review contrast and dimensions.","Original generated visuals; not print/design-software tested. Review accessibility, style and licence before sale."),
"OP-806":("Extract the ZIP and open preview.html or html/editable_listing_card.html in a browser; replace placeholder text and export/screenshot for the target platform.","Original editable layouts; check platform sizes, accessibility and brand fit. No conversion or platform endorsement is claimed."),
"OP-807":("Extract the ZIP, open html/demo.html and review css/components.css and icons/; copy the components into your project and test responsive/accessibility behaviour.","Original UI starter components; not a full design system. Keyboard, screen-reader, contrast and browser tests remain outstanding."),
"OP-808":("Extract the ZIP, audition the WAV files in an audio player/editor and use cue_sheet.csv to select effects and beds; check levels before publishing.","Original synthesized WAVs; not auditioned/mastered/loudness-normalised. Human audio quality and loudness checks remain outstanding."),
"OP-809":("Extract the ZIP, load loops in a DAW/editor and check loop seams, loudness and musical fit for each use.","Original synthesized loops; not mixed/mastered. Loop-seam and human audition checks remain outstanding."),
"OP-810":("Extract the ZIP and open svg/ and html/ files in a browser or editor; replace caption placeholders, record with a desktop screen recorder or render in a video tool, and follow storyboard.md.","HTML/CSS/SVG motion templates only — no encoded MP4/WebM. Browser rendering, accessibility and platform safe-area checks remain outstanding."),
"OP-811":("Extract the ZIP and read templates/product_blueprint.md; fill in one real product idea and use checklist.json to track validation and launch tasks.","Original planning templates; no revenue, market-fit or launch success is guaranteed. Validate with real customers."),
"OP-812":("Extract the ZIP; copy templates/sop.md and templates/raci.csv for one process, edit schematics/process-map.svg and maintain process-index.json.","Original process template pack; adapt to actual roles, risks and records. No compliance certification."),
"OP-813":("Extract the ZIP; open html/landing_starter.html and wireframes/*.svg, replace placeholders with your offer and test checkout and mobile layout.","Original wireframes and HTML/CSS starter; browser, accessibility and conversion testing remain outstanding."),
"OP-814":("Extract the ZIP; open html/inspection_form.html or site_inspection_checklist.csv and have a qualified construction/safety professional adapt and approve it for the site.","Administrative checklist template only, not a statutory inspection or safety certification. Professional safety and legal review is required before use."),
"OP-815":("Extract the ZIP; copy templates/onboarding_checklist.md and templates/handover_record.md for one client project, use onboarding_checklist.json to track progress and view schematics/onboarding_flow.svg.","Original planning templates; do not store passwords or unnecessary personal data. Adapt to your client and privacy obligations.")
,"OP-816":("Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8084, add an opportunity with validation status and log evidence.","Database-layer tests pass (2). Local-first prototype without auth/TLS; browser/HTTP routes, scoring formulas and commercial gates remain outstanding."),
"OP-817":("Extract the ZIP and open html/scorecard.html or scorecard_template.csv; score one idea using evidence, not optimism.","Original heuristic template; scores are not market proof. Customer/delivery validation outstanding."),
"OP-818":("Extract the ZIP and read templates/data-card.md and consent-checklist.md; prepare only original/authorised data and obtain legal/privacy review before any sharing.","Templates only; not legal/privacy advice; no dataset included. Qualified review and customer validation outstanding."),
"OP-819":("Extract the ZIP and read api/README.md; run python3 api/server.py --host 127.0.0.1 --port 8085, then query with the X-API-Key header using the sample CSV.","API/SQLite metering prototype; tests included. No production auth/TLS/rate limits/billing and sample data only; security/legal/customer gates outstanding."),
"OP-820":("Extract the ZIP and read templates/operations-checklist.md; use the ROI CSV only as an illustrative model, not a yield forecast.","Planning templates only; DePIN returns volatile and may be zero. Legal/tax/energy/safety and customer validation outstanding."),
"OP-821":("Extract the ZIP and review workflow.example.json, listing-copy.md, pricing-and-licence.md and security-checklist.md before adapting to a target automation platform.","Not a finished platform workflow; platform terms, compatibility, security and customer validation outstanding."),
"OP-822":("Extract the ZIP and read templates/consent-script.md, then use rights-inventory.csv and data-card.md only for authorised data; obtain privacy/legal review first.","Not legal/privacy advice; no personal data included. Consent, retention and licensing rights require qualified review."),
"OP-823":("Extract the ZIP and review phrase-pack.csv, locale-checklist.md and locale-metadata.json; have a native speaker review every phrase before use.","Sample phrases only; native-speaker and legal/date/currency review outstanding; not a full translation service."),
"OP-824":("Extract the ZIP and complete experiment-log.json with explicit permission boundaries for one harmless synthetic workflow.","Planning templates only; no autonomous spend/action is authorised. Legal/security review outstanding."),
"OP-825":("Extract the ZIP and read playbook.md, channel-matrix.csv and launch-checklist.json; apply only to one product and record real evidence.","Original planning templates; no sales or income guaranteed. Platform terms, fees, tax and rights checks outstanding."),
"OP-826":("Extract the ZIP and read hooks.csv, scripts.md and captions.md; adapt one hook/script for a real audience and verify claims/rights.","Planning templates only; no reach/virality/revenue guarantee. Platform rules, rights and disclosure checks outstanding."),
"OP-827":("Extract the ZIP and read release-checklist.md, rights-checklist.md, distribution-comparison.csv and metadata-template.json; verify distributor terms and narration rights.","Planning templates only; not legal advice. Distributor and synthetic-voice policies vary; qualified review outstanding.")
,"OP-828":("Extract the ZIP, run app/start.sh or app/start.bat (or python3 app/server.py), open http://127.0.0.1:8086 and record an asset and transaction with manual prices. Recordkeeping only — not financial/tax advice.","Database-layer tests pass (2). No live prices, exchange/custody integration, tax filing or auth/TLS; financial/tax/legal and customer gates outstanding."),
"OP-829":("Extract the ZIP and open html/compounding.html; test assumptions and read assumptions-and-risks.md. Simulation only — not financial advice.","Scenario calculator only; no live yields, protocol data, IL/gas/tax modelling; financial/legal review outstanding."),
"OP-830":("Extract the ZIP and use staking-tracker.csv and validator-due-diligence.md with verified primary-source data.","Recordkeeping template only; not financial/tax advice; no yield guarantee; validation outstanding."),
"OP-831":("Extract the ZIP and review schema/nft-metadata.schema.json, mint-planner.csv, rights-checklist.md and launch-checklist.md before any authorised NFT work.","Planning templates only; no artwork included; not legal advice; IP/securities/tax review and customer validation outstanding."),
"OP-832":("Extract the ZIP and open html/mining-calculator.html; enter real measured power/energy costs and read risk-checklist.md. Scenario only, not a profit forecast.","No live network/price data; no profit guarantee; energy/regulatory/tax review outstanding."),
"OP-833":("Extract the ZIP and use paper-trades.csv, risk-rules.json, backtest-checklist.md and journal.md for paper-only study.","Paper templates only; no signals, live data, backtest engine or execution; not financial advice; regulatory review outstanding."),
"OP-834":("Extract the ZIP and use audit-checklist.md, evidence-template.json, threat-model.md and test-evidence.csv to prepare a professional review.","Checklist only; not an audit or safety guarantee; qualified auditor and security review outstanding."),
"OP-835":("Extract the ZIP and read comparison.csv, risk-disclosure.md and decision-checklist.md; do not treat as financial/legal advice.","Decision aid only; not financial/legal/tax advice; crypto can lose all value; legal/tax review outstanding.")
,"OP-863":("Open the workbook and edit yellow assumption cells on Inputs; review Treasury_Health, Reward_Rules, Scenario_Shock and Checks_Limits.","Illustrative arithmetic only; no token, reward, solvency or compliance validation. Native Excel/LibreOffice recalculation, sensitivity, legal/tax/compliance and customer review remain outstanding; not financial advice.")
,"OP-881":("Extract the ZIP, run app/start.sh (macOS/Linux) or app/start.bat (Windows), or python3 app/server.py, open http://127.0.0.1:8081 and create a synthetic pot, mock pledge, contribution, allocation and proposal.","DB-layer tests pass (2); production-hardening tests pass (3). Records only; no custody, payments, vouchers, charity transfers, tokens or binding governance. HTTP/browser routes, accessibility, legal/privacy and customer validation remain outstanding."),
"OP-882":("Extract the ZIP, run app/start.sh or app/start.bat, or python3 app/server.py, open http://127.0.0.1:8082 and add synthetic assumptions, cost stages, reward rules, ledger events and risk items.","DB-layer tests pass (2); production-hardening tests pass (3). Records and arithmetic only; no tokens, wallets, payouts, conversion or advice. HTTP/browser routes, native recalculation, legal/economic validation and customer testing remain outstanding.")
,"OP-849":("Open the workbook and edit yellow assumption cells on Inputs and Lifetime_Cost; review Global_Allocation, Dynamic_Distribution and Checks_Limits.","Illustrative arithmetic only; source estimates conflicted and are not verified. Native Excel and LibreOffice recalculation, sensitivity, legal/tax/policy review and customer validation remain outstanding; not financial advice.")
,"OP-034":("Extract the ZIP and open html/compare.html; use materials.csv with verified datasheet values and read data-sources.md.","Educational template only; no verified materials data; engineering/safety review outstanding."),
"OP-048":("Extract the ZIP and review schema/message-envelope.schema.json, protocol-checklist.md and examples/handshake.json before any agent integration.","Planning template only; no runtime agent auth/network; security and privacy review outstanding."),
"OP-054":("Extract the ZIP and use diagnostic-checklist.md, baseline.csv and html/diagnostic.html with measured utility data.","Planning template only; savings are scenarios; verified data, conversion factors and local compliance review outstanding."),
"OP-055":("Extract the ZIP and read openapi.json, data/sample-references.csv and api-contract.md; replace sample with verified citations only.","Contract only; no live API/dataset; citation accuracy, licensing, science and security review outstanding."),
"OP-085":("Extract the ZIP and use research-plan.md, paper-research-log.csv and ai-risk-checklist.md for paper-only study.","Paper/education only; not financial advice; no live data/signals/execution; regulatory and human review outstanding."),
"OP-088":("Extract the ZIP and read architecture-notes.md, comparison.csv, schema/state-transition.json and svg/logic-states.svg as educational material.","Educational only; not a quantum simulator or hardware design; primary-source and specialist review outstanding."),
"OP-124":("Extract the ZIP and open html/dashboard.html; enter measured waste/resource data into waste-log.csv and read kpi-definitions.md.","Template only; no live meter integrations; measured data and local compliance review outstanding."),
"OP-136":("Extract the ZIP and open html/dashboard.html; review alert-rules.json, sensor-readings.csv and security-and-safety.md before any device use.","Template only; no device connections or automatic alerts; safety, calibration and security review outstanding.")
}
def text(b):return b.decode("utf-8")
def hashb(b):return hashlib.sha256(b).hexdigest()
def manifest_index():
    out={}
    for p in sorted((ROOT/"products/evidence").glob("batch-*-manifest.json")):
        d=json.loads(p.read_text());batch=p.name.split("-")[1]
        for path,m in d["files"].items():
            if path in out:raise ValueError("Duplicate manifest path")
            out[path]=(batch,m)
    return out
def audit_workbook(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:raise ValueError("Workbook ZIP integrity")
        names=z.namelist()
        if any(n.startswith("xl/externalLinks/") or "vbaProject" in n for n in names):raise ValueError("Unexpected external link/macro")
        wb=ET.fromstring(z.read("xl/workbook.xml"));sheets=[s.get("name") for s in wb.findall(".//s:sheet",NS)]
        formulas=0;errors=0
        for n in names:
            if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"):
                e=ET.fromstring(z.read(n));formulas+=len(e.findall(".//s:f",NS));errors+=len([c for c in e.findall(".//s:c",NS) if c.get("t")=="e"])
        if errors or not formulas:raise ValueError("Workbook formula/error structure")
        return {"sheets":sheets,"formula_cells":formulas,"cached_error_cells":errors}
def audit_one(path):
    data=path.read_bytes();flags=[];counts=Counter();names=[];readme="";license_inside=False;workbooks=[];schema={};reports=[];cases=[]
    if path.suffix==".xlsx":
        workbooks=[audit_workbook(data)];kind="spreadsheet"
    else:
        kind="ZIP package"
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=sorted(z.namelist())
            if z.testzip() is not None or len(names)!=len(set(n.casefold() for n in names)):raise ValueError("Invalid or duplicate archive entries")
            for n in names:
                p=PurePosixPath(n)
                if p.is_absolute() or ".." in p.parts or "\\" in n:raise ValueError("Unsafe archive path")
                b=z.read(n);ext=p.suffix.lower();counts[ext or "other"]+=1
                if n=="LICENSE.txt":license_inside=b==(ROOT/"LICENSE").read_bytes()
                if n=="README.md" or n=="START_HERE.txt":readme=text(b)
                if n=="schema.json":schema=json.loads(b)
                if n=="report-spec.json":reports=json.loads(b)
                if n=="cases.json":cases=json.loads(b)
                if ext==".py":ast.parse(text(b),filename=n)
                if ext==".json":json.loads(b)
                if ext==".csv":
                    rs=list(csv.reader(io.StringIO(text(b))))
                    if not rs or not rs[0] or len(set(rs[0]))!=len(rs[0]) or any(len(r)!=len(rs[0]) for r in rs):flags.append({"type":"CSV structure review","file":n})
                if ext==".svg":ET.fromstring(b)
                if ext==".xlsx":workbooks.append(audit_workbook(b))
                if ext==".html":
                    parser=HTML();parser.feed(text(b))
                    if not parser.lang or len(set(parser.ids))!=len(parser.ids) or any(i not in parser.ids for i in parser.labels):flags.append({"type":"HTML semantic review","file":n})
                if ext in {".md",".txt",".html"} and "LICENSE" not in n.upper():
                    for i,line in enumerate(text(b).splitlines(),1):
                        if HYPE.search(line):flags.append({"type":"wording review (not proof of unsupported claim)","file":n,"line":i})
    return {"kind":kind,"members":names,"types":dict(sorted(counts.items())),"embedded_exact_mit_license":license_inside,"workbooks":workbooks,"readme":readme,"schema":schema,"report_specs":reports,"cases":cases,"flags":flags}
def first_use(oid,a):
    if oid==DESK_BUNDLE:
        return ("Extract the ZIP and open the top-level `index.html`. Select **Try example** and inspect J-41. For paper records, open the [four fillable A4 forms](Site_Desk.pdf).",
                "J-41 has 12 of 20 bays complete, two open reports and three hired units out, including one overdue. [Follow the handover walkthrough](../../docs/site-desk.md).")
    if oid in DESK:
        sheet=DESK[oid]
        pdf=sheet["slug"]+".pdf"
        return (f"Extract the ZIP and open `index.html`. Choose **Try example** or open the [fillable A4 form]({pdf}) for manual use.",
                sheet["check"]+" Choose **New file** to start fresh. Save JSON before closing. [Supervisor edition](../OP-198/README.md).")
    if oid=="OP-307":return ("Extract ZIP and open `EquipmentHire.html` in an actual browser. Add a planned hire reference, equipment, job, quantity and dates. Edit when issued or returned.", "Choose review date for return reminders. Save JSON backup manually; reopen to resume, export CSV or print visible records. No booking, cost, equipment availability or safety claim. Device and buyer validation remain open.")
    if oid=="OP-195":return ("Extract ZIP and open `SiteDiary.html` in an actual browser. Fill date, site/job reference and work progress; save JSON backup before closing.", "Reopen backup, export CSV or print/PDF draft. No autosave, attachments, sensitive records or safety/compliance claims; use the organisation’s approved records separately. Physical device and buyer validation remain open.")
    if oid in STAYBOOK:
        form=STAYBOOK[oid]
        pdf=form["slug"]+".pdf"
        return (f"Open the [fillable worksheet and worked example]({pdf}) for manual entry. For automatic checks, extract the ZIP, open `index.html` and choose **Try example**.",
                form["check"]+" Choose **New file** for your own entries. Use **Save JSON** before closing. [All five sheets in one file](../staybook/README.md).")
    if {"example.json", "ledger.py", "reports.py"}.issubset(a["members"]):
        from build_shiftbook import instructions
        return instructions(int(oid[3:]))
    if oid in NOTES:
        if oid in BUNDLES:
            return ("Use the versioned delivery edition. Open each workbook separately and follow its cell-by-cell synthetic example.","Original bundle components are unchanged. "+NOTES[oid])
        return ("Use the versioned delivery edition and follow START_HERE.md in a private workbook copy. Worksheet(s): "+", ".join(a["workbooks"][0]["sheets"])+".",NOTES[oid])
    if oid in HARBOUR:return HARBOUR[oid][3],HARBOUR[oid][5]
    if oid in MISC:return MISC[oid]
    if "schema.json" in a["members"]:
        tables=", ".join("`"+x+"`" for x in a["schema"])
        first="Copy the blank records from `templates/` to a private folder. The linked tables are "+tables+". Run `python validate.py example` before editing."
        second="The included synthetic example checks required IDs, fields and links."
        if "report.py" in a["members"]:
            labels=", ".join(x["name"].replace("_"," ") for x in a["report_specs"])
            second+=" Run `python report.py example` to inspect "+labels+"."
        return first,second+" Results are entered records, not independent proof of rights, payment or compliance."
    if "model.cjs" in a["members"] and a["cases"]:
        c=next(x for x in a["cases"] if "expected" in x);desc=", ".join(k+"="+str(v) for k,v in c["input"].items());result=", ".join(k+"="+str(v) for k,v in c["expected"].items())
        return ("Open `index.html` locally and run `node test.cjs` for the supplied calculation examples.","One synthetic kernel example: "+desc+" → "+result+". Values are illustrative; full native compatibility is not established.")
    if "calc.js" in a["members"]:
        details={"OP-743":"Enter nominal face value, coupon, payment frequency, maturity and purchase price.","OP-753":"Enter hypothetical property purchase, expenses, rental and financing assumptions.","OP-758":"Enter hypothetical price, variable cost and fixed cost to compare contribution.","OP-780":"Enter hypothetical subscribers, churn, signups, monthly fees and costs."}
        return ("Open `index.html` locally. "+details[oid],"Run `node test.cjs` against the included model. No live prices, tax, trading or external execution.")
    raise ValueError("Missing first-use review for "+oid)
def description(a,oid,registry):
    if oid==DESK_BUNDLE:
        return "Site Desk joins job progress and site follow-ups with equipment hire references. It also includes staff training and maintenance histories. The six original downloads are included under `components/`."
    if oid in DESK:
        return DESK[oid]["intro"]+" "+DESK[oid]["boundary"]
    if oid=="OP-307":return "Portable offline multi-record hire board for planned issue and return dates, factual status, review-date reminders and record export."
    if oid=="OP-195":return "Portable single-day offline diary for factual work progress, observed conditions, resource references, delays and handover."
    if oid in STAYBOOK:
        return STAYBOOK[oid]["lead"]+" "+STAYBOOK[oid]["boundary"]
    if oid=="OP-096": return "Plotmarks includes three plant marker shapes, a six-piece sheet, editable lettering and matched SVG and DXF drawings."
    if oid=="OP-105": return "Paper Bridge Lab compares three paper shapes across nine trials. It includes a printable investigation and a recorder for mean drop, range and CSV export."
    if oid == "OP-849": return "Illustrative lifetime cost and global allocation scenario workbook."
    if oid == "OP-863": return "Illustrative reward treasury and emission-rate scenario workbook."
    if oid == "OP-881": return "Full-stack recordkeeping prototype for impact funding pots, pledges, contributions, allocations and governance simulation."
    if oid == "OP-882": return "Full-stack recordkeeping and simulation console for lifetime costs, reward rules, treasury events and risk registers."
    if oid in NOTES:
        return {"OP-001":"Gross-pay and paid-hours workbook for recorded shifts.","OP-002":"Cash income and expenditure workbook.","OP-003":"Invoice draft and payment-tracking workbook.","OP-004":"12-month cash-flow and operating-result worksheet.","OP-008":"Separate job and action administration registers.","OP-101":"Mileage estimate and actual vehicle expenditure records.","OP-103":"Training record and expiry-reminder workbook.","OP-104":"Equipment inventory and service-reminder workbook.","OP-010":"Four independent starter finance workbooks.","OP-011":"Five independent contractor-administration workbooks."}[oid]
    # The package's own short title and purpose are evidence; avoid copying generic boilerplate.
    if oid in HARBOUR:return HARBOUR[oid][2]
    if oid in MISC:
        return {'OP-275':'Three original flat decorative cut profiles: Window Grid, Hex Grid and Ribbon Slots, with closed DXF/SVG paths and PNG previews.','OP-287':'Three coordinated UI themes: Moss, Ember and Tidal. 36 transparent PNGs and 36 editable SVGs: panels, button states, inventory slots, bars and four icons. Includes an original Godot demo.','OP-299':'Local-first full-stack rectangular area and whole-pack estimator with editable quantity groups, waste allowance, CSV export and SQLite archive.','OP-443':'Original stereo LV2 saturation effect, compiled Linux x86-64 bundle, portable C source and three manual drive/mix/level settings.','OP-126':'Local electrical-demand and solar scenario calculator with editable appliance groups, browser and SQLite modes and CSV export.','OP-259':'Three original geometric poster designs: Solar Arc, Tidal Lines and Terrace Grid. Each includes an editable SVG, A4 and A3 PDF, A4 300 dpi PNG and preview.','OP-446':'Local video application for user-supplied MP4 or WebM imports, start/end trim, native MP4/WebM exports, project archive and deletion.','OP-248':'Two unpowered robotics mounting-plate concepts with separate L-brackets; compact and extended sizes.','OP-249':'Two original nested plant nursery tray concepts with drain apertures and an open collection reservoir.','OP-285':'Two original stylised rigid robot characters, Moss Scout and Dune Courier, with one synchronized scan clip per GLB.','OP-245':'Two original removable-lid electronics enclosure concepts, compact and wide.','OP-398':'Original passive low-voltage educational divider board with editable KiCad layout and interchange files.','OP-286':'Six original low-poly environmental modules and a complete research-garden scene.','OP-459':'Three original procedurally tileable surface choices: kiln ochre, river slate and brushed copper.','OP-471':'Responsive local-first WAV analysis app with real HTTP API, PCM16 analysis, SQLite reports and CSV export.','OP-244':'Three matched-footprint, non-load-bearing desktop organisation trays.','OP-272':'Three original conceptual physics diagrams, each with light and dark variations.','OP-448':'Two original silent motion backgrounds, with an intentionally clear left title area.','OP-453':'Read-only Godot editor scene-inventory plugin with a runnable synthetic scene.',"OP-006":"Twelve reusable prompts for bounded engineering work.","OP-007":"Local workflow specification, evidence checklist and gate example.","OP-012":"Three editable AI team configuration profiles.","OP-013":"Twelve printable maths problems with a separate answer key.","OP-014":"Original short guide to testing a digital-product offer.","OP-015":"Editable business scope, action and handover documents.","OP-016":"Ten spreadsheet formula examples and sample data.","OP-017":"Original parametric desk cable sorter with STL and 3MF geometry.","OP-018":"A small Python developer starter with a runnable CLI.","OP-019":"Local Git review workflow and evidence record.","OP-090":"Linked Markdown research and decision vault.","OP-091":"Printable seven-day planner.","OP-092":"Original standalone landing-page starter.","OP-094":"Original responsive CSS and HTML component examples.","OP-095":"Twelve original SVG utility icons.","OP-097":"Engineering requirement, test and revision records.","OP-098":"Read-only local checksum inventory utility.","OP-744":"Local share transaction evidence and cash-summary ledger.","OP-768":"Linked editorial, production and content performance records.","OP-773":"Affiliate offer, link, commission and review records.","OP-784":"Original allowlisted local static-content plugin example.","OP-785":"Storage-only checklist browser extension starter.","OP-786":"Plugin candidate, dependency, compatibility and licence review records.","OP-794":"Local searchable product-documentation kit.","OP-795":"Local outline and bounded excerpt utility.","OP-043":"Local-first full-stack invoice management PWA prototype.","OP-045":"Local-first full-stack contractor management PWA prototype.","OP-052":"Browser Web Audio synth pad and delay effect plugin pack.","OP-100":"Original SVG sprite, tile, background and UI game asset pack.","OP-142":"Animated SVG and CSS/HTML motion template pack.","OP-251":"Original parametric STL, DXF and SVG design bundle.","OP-270":"Original SVG icons, backgrounds and procedural PNG stock images.","OP-438":"Original synthesized WAV starter sample library.","OP-796":"Client services agreement starter template pack (not legal advice).","OP-797":"Mutual NDA and confidentiality starter template pack (not legal advice).","OP-798":"Website design and development contract starter template pack (not legal advice).","OP-799":"Subcontractor agreement and statement-of-work starter template pack (not legal advice).","OP-800":"Licensing and commercial-use agreement starter template pack (not legal advice).","OP-801":"Privacy, terms and refund policy starter template pack (not legal advice).","OP-802":"Freelance quote, proposal and scope-change template pack.","OP-803":"Local-first full-stack appointment and booking manager PWA prototype.","OP-804":"Local-first full-stack expense claims and receipt register PWA prototype.","OP-805":"Original construction and trade stock illustration pack (SVG/PNG).","OP-806":"Social media and product listing image template pack.","OP-807":"SVG icon and CSS/HTML dashboard component starter pack.","OP-808":"Original synthesized podcast and short-form sound pack.","OP-809":"Original synthesized ambient background music loop pack.","OP-810":"HTML/CSS/SVG short-form video caption and thumbnail templates (no encoded video).","OP-811":"Product launch blueprint and checklist template pack.","OP-812":"Business process and SOP blueprint template pack.","OP-813":"Website wireframe and landing-page blueprint template pack.","OP-814":"Construction site inspection checklist and schematic template pack.","OP-815":"Client onboarding and handover blueprint template pack.","OP-816":"Local-first full-stack product validation sprint tracker PWA prototype.","OP-817":"Commercial readiness scoring CSV/HTML template pack.","OP-818":"AI training-data licensing readiness templates (rights-first, no dataset).","OP-819":"Pay-per-query dataset API starter (Python stdlib + SQLite metering).","OP-820":"DePIN hardware operations blueprint templates (no yield claims).","OP-821":"Automation-template marketplace starter pack.","OP-822":"Voice and activity data licensing rights templates (no personal data).","OP-823":"Localisation readiness and starter phrase pack.","OP-824":"Autonomous agent experiment log and permission checklist.","OP-825":"Build-once, sell-many product playbook.","OP-826":"Short-form video hook, script and caption starters.","OP-827":"Audiobook and AI narration release checklist pack.","OP-828":"Crypto and fiat recordkeeping portfolio ledger PWA prototype.","OP-829":"DeFi compounding and yield scenario calculator (simulation only).","OP-830":"Staking reward tracker and validator due-diligence checklist.","OP-831":"NFT collection launch, provenance and rights pack.","OP-832":"Mining profitability and energy cost scenario calculator.","OP-833":"AI trading and scalping paper-backtest log (paper only).","OP-834":"Blockchain and smart-contract audit checklist pack.","OP-835":"Centralised vs decentralised finance comparison and risk disclosure pack.","OP-034":"Materials comparison template with offline index calculator.","OP-048":"Agent communication JSON envelope schema and protocol checklist.","OP-054":"Resource-efficiency diagnostics checklist and offline scenario calculator.","OP-055":"Scientific reference API OpenAPI contract and sample data template.","OP-085":"Autonomous financial research paper-only templates (not advice).","OP-088":"Binary, ternary and quantum architecture educational reference pack.","OP-124":"Waste and resource reduction dashboard template.","OP-136":"IoT sensor monitoring dashboard template and safety checklist."}[oid]
    lines=a["readme"].splitlines();remaining=[x.strip() for x in lines if x.strip() and not x.startswith("#")]
    return remaining[0] if remaining else registry[oid]["Opportunity"]
def build():
    registry=read_registry();m=manifest_index();editions=json.loads((ROOT/"products/evidence/batch-006-delivery-editions.json").read_text())["editions"]
    rows=[];records=[];count=Counter()
    for oid,r in registry.items():
        stage=r["Build status"]
        base={"Item ID":oid,"Opportunity":r["Opportunity"],"Build stage":stage,"Artifact SHA256":"","Quality stage":"planned; no artifact to review","First-use guide":"","Distribution licence":"","Review findings":"","Commercial acceptance":"not established"}
        if stage=="spec":base["Quality stage"]="canonical asset linked; rights/content qualification outstanding"
        if stage not in {"prototype","beta","built","released"}:rows.append(base);continue
        if not r["Artifact or app URL"].startswith("https://github.com/jayprophit/passive-incomes/blob/main/products/"):
            base["Quality stage"]="external canonical artifact; separate qualification required";rows.append(base);continue
        p=artifact(r);rel=str(p.relative_to(ROOT));batch,meta=m[rel];sha=hashb(p.read_bytes())
        if sha!=meta["sha256"] or p.stat().st_size!=meta["bytes"]:raise ValueError("Artifact integrity "+oid)
        a=audit_one(p);first,check=first_use(oid,a);desc=description(a,oid,registry)
        base["Artifact SHA256"]=sha;base["Quality stage"]="artifact structure/content scan; concise first-use guide"
        base["First-use guide"]=f"products/{oid}/README.md"
        base["Distribution licence"]="exact MIT text embedded" if a["embedded_exact_mit_license"] else "original relies on repository licence; v0.2 delivery edition includes full MIT text" if oid in editions else "review required"
        base["Review findings"]="; ".join(x["type"]+": "+x["file"] for x in a["flags"]) or "No flags in bounded wording/structure scan; human review still required"
        if oid in editions:base["Review findings"]+="; self-contained licence and example edition created"
        rows.append(base);count["prototypes"]+=1;count["flagged_products"]+=bool(a["flags"]);count["original_embedded_licence"]+=a["embedded_exact_mit_license"];count["delivery_editions"]+=oid in editions
        proof=next((path.name for path in sorted((ROOT/"products/evidence").glob("batch-"+batch+"-*-tests.json"))),None)
        output=[f"# {oid} — {r['Opportunity']}","",f"**Build stage: {stage} · original artifact**", "",desc,"",f"[Original artifact]({p.name})"]
        if oid in editions:
            e=editions[oid];output+=["",f"[Delivery edition 0.2]({(ROOT/e['path']).relative_to(ROOT/'products'/oid).as_posix()}) — original workbook bytes, full licence, cell-by-cell synthetic examples."]
        output+=["","## First use","",first,"",check,"","## Evidence and boundaries","",r["Notes"],"",f"Original SHA-256: `{sha}`","",f"[Artifact manifest](../evidence/batch-{batch}-manifest.json)"+(f" · [Recorded tests](../evidence/{proof})" if proof else "")+" · [MIT licence](../../LICENSE) · [Quality standard](../../docs/product-quality-standard.md)",""]
        if a["flags"]:output+=["## Review flags","",base["Review findings"],""]
        creative_supplements = {'OP-100': ('OP-100_Field_Station_Game_Props.zip', 'Original four-prop 3D collection: Blender, GLB and OBJ/MTL; native Blender and Godot GLB import evidence.'), 'OP-438': ('OP-438_FieldSignal_UI_Sound_Library.zip', 'Eight original non-musical WAV/FLAC effects; native lossless decode and PCM verification.')}
        if oid in creative_supplements:
            filename, summary = creative_supplements[oid]
            output += ["## Additional native-tested edition", "", f"[{filename}]({filename}) — {summary}", "", "[Native tests](../evidence/batch-creative012-native-tests.json) · [Exact artifact manifest](../evidence/batch-creative012-manifest.json)", ""]
        if oid == "OP-092":
            output += ["## Free customization edition 0.2", "", "[Download the offline customizer](delivery/OP-092_Customization_Edition_v0.2.zip). Original MIT starter ZIP preserved byte-for-byte, editable local draft and fixed palettes, sandboxed preview and script-free static HTML export with exact MIT licence. Use the fictional sample and local JSON draft backup; no account, data collection, publishing, payment or sales.", "", "[Exact edition manifest](../evidence/batch-landing-customizer-manifest.json) · [Local tests](../evidence/batch-landing-customizer-local-tests.json) · [Hosted browser test](../../tests/test_landing_customizer.py). Physical devices, full accessibility, independent, buyer and commercial qualification remain open.", ""]
        (ROOT/"products"/oid/"README.md").write_text("\n".join(output),encoding="utf-8")
        # Exclude raw prose and underlying sensitive/local data from quality evidence.
        records.append({"id":oid,"artifact":rel,"sha256":sha,"batch":batch,"kind":a["kind"],"member_count":len(a["members"]),"file_type_counts":a["types"],"workbooks":a["workbooks"],"embedded_exact_mit_license":a["embedded_exact_mit_license"],"delivery_edition":editions.get(oid,{}).get("path"),"first_use":first,"example_or_check":check,"flags":a["flags"],"review_limit":"bounded automated content/structure scan and product-specific onboarding review; no native app, independent rights, buyer or sale acceptance"})
    reg=ROOT/"registry/product-quality-register.csv"
    with reg.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    evidence={"batch":"006","date":"2026-12-29","registered_opportunities":len(rows),"prototype_artifacts_reviewed":count["prototypes"],"original_packages_with_embedded_license":count["original_embedded_licence"],"delivery_editions":count["delivery_editions"],"flagged_products":count["flagged_products"],"scope":"Current artifacts checked without changing artifact bytes or registry statuses. Static syntax/structure and bounded wording scan; not an AI-authorship detector, full security audit, human fact-check or commercial release.","records":records}
    (ROOT/"products/evidence/batch-006-quality-audit.json").write_text(json.dumps(evidence,indent=2,ensure_ascii=False)+"\n")
    print(f"PASS: {len(rows)} quality rows; {count['prototypes']} current artifacts reviewed; {count['delivery_editions']} licensed delivery editions; {count['flagged_products']} review flags")
if __name__=="__main__":build()

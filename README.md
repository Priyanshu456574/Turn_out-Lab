# Turnout Lab — CampusFest Growth Command Center

Original assignment solution, Challenge A, Bengaluru. Author: Rachit Jhariya (as on final presentation; verify before submission). All historical records are synthetic; all next-edition numbers are planning assumptions.

## Run the working prototype

Requires Python 3.10+; no dependencies. Unzip and run in a terminal:

```sh
cd Turnout_Lab_Submission_Final
python server.py
```
Open http://localhost:8000. The application uses SQLite, created on first run, to persist scenario edits, campaign observations and tasks. The original workbook and JSON copy are included. Run `python test_core.py` to check deterministic calculations and guardrails. The server binds to localhost by default. Do not commit credentials or the SQLite state to a public repo. To enable a live AI analyst, set an API key server-side:

```sh
export AI_API_KEY='your Gemini API key'
export AI_MODEL='gemini-2.5-flash'
python server.py
```
For an OpenAI-compatible endpoint, additionally set `AI_BASE_URL` and `AI_MODEL` to the provider-supported endpoint/model. The app uses chat completions and function calling, so confirm provider support. No key is embedded. Without a key, a labelled bounded local calculation mode is available. A live Gemini request was attempted but DNS resolution failed before authentication. For evaluation, configure a key and test before sharing; host the Python process on a persistent-disk host (or record a working demo). This is a local single-team prototype; do not expose publicly without authentication, request limits and access controls. No public deployment was performed.

## Challenge selection: source audit

Both original workbooks were read directly, via OOXML values (the workbook library import timed out). Sponsor: 180 brands, 270 contacts, 58 opportunities, 24 confirmed opportunities by the end of 11 Apr 2025; reported confirmed value INR 22.4L, cash-type value INR 20L. No receipt ledger; source Read me explicitly disclaims evidence of bank receipt. Attendee: 2,050 verified external visitors and complete data for the requested north star. Choose A because its final outcome is directly observable and feedback loops are shorter, not because shortlisting is guaranteed.

## Data and metric definitions

`Attendee_Dataset_original.xlsx` is unchanged. `source.json` is a materialized copy; date fields retain Excel serial values (epoch 1899-12-30, IST). Raw data imported to SQLite with table names derived from sheet names. Historical view recalculates as of the end of selected day: stable ID deduplication, external person filter, latest eligible registration history per registration ID, admitted AND verified check-ins counted once by person across both days, net spend including credits. Historical reach is summed anonymous counts, not unique people. Attribution is observational. Campaign CPA = net spend / campaign verified visitors; overall cost includes walk-ins, whose attribution is unknown. Historical targets are versioned by effective date. No actual future data is injected. The next-edition scenario is manually editable, while observed results update execution analytics separately. The committed plan stays manually editable; a separate directional pilot scenario recalculates with saved pilot evidence and automated WAIT/SCALE PROVISIONALLY/CHANGE/STOP decisions. Source tables: People, Daily Marketing, Registrations, Registration History, Check-ins, Campaigns, Targets; raw engagement table available for SQL.

Historical final: 666,297 reported reach, 3,625 identified external people (3,500 campaign + 125 walk-ins), 2,800 registered, 2,500 confirmed, 1,925 registered verified attendees + 125 walk-ins = 2,050 total. 575 confirmed did not attend. ₹274,000 net cost; goal 2,200; budget cap ₹300,000. Daily distinct arrivals 1,430 / 1,345; 725 repeated across days, 3,250 admission events. Observed peak 400 admissions/hour, not rated gate capacity. Paid Social and Creator Partners cost ₹152,000 for 515 attributed visitors (55.5% spend, 26.8% of registered visitors). College Partnerships + referrals cost ₹50,000 for 660 (₹75.76 per visitor). No causal claim.

## Forecast: bottom-up incremental cohorts

Fixed planning cap ₹300,000, comparable three-month campaign; new bets concentrated in the final six weeks, five workstream owners (growth, campus, CRM, experience, paid) plus venue ops; 2,000 volunteer hours is NOT assumed. Start with retained historical mix, cut Paid Social ₹30k and Creator Partners ₹35k. Apply proportional spend-to-volume response to each historical metric only for these two channels; this is an assumption, not an estimated marginal response. Historical spend ₹274k - ₹65k = ₹209k; loss 213 unique registered arrivals (round at aggregate level). Retained campaign funnel: 517,883 anonymous reach events, 2,900 identified, 2,373 registrations, 2,141 confirmed, 1,712 registered attendees + 125 walk-ins = 1,837. The 125 walk-ins are held constant and not double counted. Identified excludes walk-ins until total. Baseline repeatability assumed, not historical cohort reuse. 527 identified nonregistrants remain; projected 429 confirmed no-shows. Intervention allocations are disjoint by unique person ID; new acquisition excludes retained identities and other new channels; B2 only existing nonregistrants; B3 only existing confirmed contacts, excludes B2 and new cohorts. A 300-person reachable rescue pool must be verified including consent; B3 treats a larger confirmed cohort and targets additional arrivals, not individually known future no-shows. The B3 lift is a scenario assumption estimated against a randomized holdout, not an observed causal result.

| Bet | Base funnel (reach opportunities, new people, registrations, confirmed, incremental attendance) | Stretch funnel | Base / stretch spend |
|---|---|---|---|
| B1 Campus squad passes | 8,000, 1,000, 640, 512, 400 | 12,000, 1,500, 960, 768, 600 | 40k / 50k |
| B2 Intent rescue | 0, 0, 60, 54, 45 | 0, 0, 96, 86, 72 | 8k / 10k |
| B3 Arrival concierge | 0, 0, 0, 0, 100 | 0, 0, 0, 0, 160 | 18k / 21k |
| B4 High-intent micro ads | 30,000, 160, 80, 64, 40 | 50,000, 280, 140, 112, 70 | 10k / 10k |
| B5 Celebrity awareness | 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0 | 0 / 0 |

B1 audience supply: 20/30 signed college clubs × 400 reachable students per club (assumed); 12.5% identify; 64% register; 80% confirm; 78.125% attend. B4 targeted local audiences (30k/50k reported reach, 0.53%/0.56% identify, 50% register, 80% confirm, 62.5% attend). Paid stretch needs better creative/distribution at fixed spend. B2 300 eligible existing leads (historically 700 nonregistrants, 160 opted out; future consent and eligibility still require validation); 20%/32% incremental registration against control, 90% confirm, 83.3% attend. B3 1,000 existing confirmed contacts treated (assumed eligible), +10/+16 percentage-point absolute attendance lift against holdout; cap at available no-shows. B5 rejected as paid reach without attendance evidence; illustrative ₹50k needs ≥334 incremental visitors at ₹150 CPA. Base spend ₹285k; stretch ₹300k; reserve ₹15k released only after tests. Base 2,422 (+18.1%), stretch 2,739 (+33.6%); final funnels 4,185/4,805 identified, 3,153/3,569 registrations, 2,771/3,107 confirmations; registered attendees 2,297/2,614 + 125 walk-ins. Blended CPA ₹117.67/₹109.53. Reach sums (555,883/579,883) combine platform event counts and contact opportunities, not unique reach; show separately on slide. Base and stretch are conditional forecasts, not guarantees.

Capacity assumption: 3,000 distinct external visitors across two days, 2,100 daily distinct external admissions, 400/hour observed historical throughput as planning guardrail, occupancy and repeat visits separate. Require written venue, fire/safety and gate staffing validation before scaling; if capacity drops to 2,400 the base and stretch cap at 2,400. Schedule arrival slots and use real-time queue monitoring. Do not market beyond verified capacity. Sensitivity: 20% weaker squad yield reduces base by 80 and stretch by 120; zero concierge lift reduces by 100/160; if cuts lose 50% more attendance than expected subtract ~107. Combined base downside ~2,135. Risk of overlap must be measured via IDs and holdout.

## Prioritization and experiment design

Rank using weighted judgment: 30% impact, 30% cost efficiency, 25% evidence, 15% feasibility. Scores (impact, cost, evidence, feasibility): B1 (9,9,7,7) = 8.2; B2 (4,6,8,8) = 6.2; B3 (6,6,5,7) = 5.9; B4 (4,3,5,7) = 4.4; B5 (3,2,2,3) = 2.45 (2.5 rounded). Scores are judgment, not measurements. B1 scale (₹100 per incremental visitor base); B2 controlled test (₹178); B3 pilot (₹180; direct no-show recovery); B4 constrained test (₹250 base, ₹143 stretch); B5 no budget. B1: randomize matched colleges to pilot/control; track verified attendance per eligible student, club participation, CPA and registration rate. B2: randomize consenting nonregistrants by person ID; primary incremental registrations, final verified arrivals. B3: randomize eligible confirmed persons; leading arrival-plan completion, final check-in lift; no false promise from intent. B4: geographically separate test/control or randomized conversion-lift test; predicted verified CPA and opt-outs; exclude existing IDs. B5: only reconsider if sponsor funds pilot, measurable incremental verified CPA <=150. thresholds in plan.json and deck; 4 matched colleges and ≥100 identified for B1; ≥100 eligible across treatment/control for B2; ≥200 confirmed across treatment/control for B3; ≥50 paid registrations for B4. Sample sizes are operational minimums, not statistical power guarantees. Record baseline, holdout, sample sizes and uncertainty; don't extrapolate early signal as proven attendance. T-42 kickoff; T-35 first pilots; T-21 release funds; T-14 rescue; T-3 concierge; T+2 reconciliation.

## Research (external, not dataset values)

- Ministry of Education AISHE 2021–22, Bengaluru Urban district had 1,106 registered colleges, a useful distribution-density proxy rather than a current addressable student count: https://www.education.gov.in/sites/upload_files/mhrd/files/statistics-new/AISHE%20Book_2021-22_4.pdf
- Randomized reminders study, clinic domain (supports testing reminders, not copying attendance lifts into a college festival): https://pubmed.ncbi.nlm.nih.gov/35609163/
- RISA public product positioning as an AI operating system for oncology: https://www.risalabs.ai/ ; used only to inform workflow-centric product design, not assumed hiring preferences.

## Allocation and resources

Retained budgets (₹k): Campus Ambassadors 42, Paid Social 63, Creators 24, College Partnerships 31, Referrals 19, Organic 14, Community 16 = 209. Base new bets 76k; reserve 15k. Illustrative stretch reserve: 10k campus, 2k rescue, 3k concierge; release in stages by validated marginal CPA, consent and capacity. Team: campus lead + 4 volunteers and club captains; CRM lead + 1 volunteer; experience lead + 3 volunteers; paid lead + shared design support. Timeline: campus T−42 to T−7; rescue T−35 to T−14; concierge T−21 to T−1; micro ads T−35 to T−7; celebrity review T−28. Assumptions subject to team availability.

## Product demo / test checklist

1. Open historical 20 Apr: 2,050 visitors, 2,800 registrations, 2,500 confirmed, ₹274k. Select 1 Mar: 0 attendees, 1,144 registrations, 935 confirmed. The deterministic snapshot excludes future check-ins and statuses; AI SQL is isolated to the selected date.
2. Next-edition base 2,422 and stretch 2,739. Change capacity to 2,400, save; both forecast outputs cap at 2,400. Change a budget and verify guardrails; reload to verify persistence. Restore original capacity before demo.
3. Enter simulated observed spend, registrations, confirmed, attendees in Execution; saved observations drive actual CPA and AI context. No historical data overwritten.
4. AI (after key configuration): ask compare Paid Social and College Partnerships as of 20 Apr; follow up “what if capacity falls to 2,400?”; edit capacity and ask again. Ask “what was actual venue capacity?” Expected: unknown, 3,000 is assumed; 400/h is observed not rated. Ask raw engagement question at the final snapshot “How many distinct external nonregistrants opted out?” Model should use read-only SQL. Earlier-date SQL is isolated to date-filtered data. The AI should acknowledge unsupported questions. Ask to create a pilot task, then confirm; task appears in board, persists on reload. Never auto-create.
5. Test source query independently against stable-ID counts. AI uses current snapshot + scenario + task records + read-only SQL on original source tables. It is grounded retrieval, not fine-tuning; numerical outputs must be verified. SQL tool limits rows, runtime and read-only access; user confirmation controls task changes.

## Limitations and ownership

Local app only, no live tracking integrations or authentication, no automatic inference of campaign causality, no event-level venue capacity facts, no external AI key verified. The original workbook is synthetic, and future model rates and budgets are assumptions. Campaign observation data is manually entered and cumulative; pilot treatment/control differences are directional, not a statistical significance engine. Anonymous reach cannot be deduplicated across platforms. Historical snapshots and scenario budget/forecast validations tested in Python; live AI requires user-provided key and validation. Built from scratch using Python standard library, SQLite, HTML/CSS/JS and ReportLab; no paid template or prior assignment solution copied.


## Verification of this package

The forecast is synchronized with the final presentation (2,422 / 2,739). `test_core.py` checks historical totals, both forecasts, a reduced capacity scenario, invalid inputs and SQLite persistence. See `TEST_RESULTS.txt`. Original workbook byte-for-byte matches the supplied attendee workbook. This is not a claim of browser-based or live AI end-to-end testing. The committed scenario remains manually editable; the new pilot evidence module computes a separate directional forecast and decision rules. Full live AI and browser verification remain incomplete.

## Copilot upgrade (latest implementation — supersedes earlier AI setup notes)

See [COPILOT_GUIDE.md](COPILOT_GUIDE.md) for the two clearly labelled modes, run instructions, follow-up demo, unfamiliar-question tests, and evidence collection steps. The latest backend uses `copilot.py` for date-isolated historical SQL, fresh analytical context, capacity/budget simulations and server-confirmed task proposals. `python3 -m unittest test_core test_copilot test_decisions -v` runs 24 deterministic/mocked tests; live model and deployed demo remain unverified. Local mode is not a general LLM. Forecast assumptions remain manual; control-group inputs now support directional early-signal analysis, not definitive causal recommendations.

## Final release: pilot evidence and live verification

Execution → Pilot evidence accepts simulated acquisition denominators, spend, registrations, club counts, opt-outs, and treatment/control early outcomes. The engine checks minimum pilot sizes, prioritizes opt-out safety, computes early lift and projected CPA, and updates a separate directional base forecast for B1/B2/B4. B3 arrival-plan completion is a proxy, not a reason to change attendance assumptions. STOP does not erase already acquired attendees; the forecast is a hypothetical full-budget outcome, not a spending command. Group arrival fields are stored for future validation but are not automatically interpreted as causal estimates. No automatic budget transfers. The original 2,422/2,739 scenarios are retained and match the PDF.

Run `python3 live_check.py` after setting a fresh API key in the shell. This exercises ten live questions (including follow-ups, unfamiliar SQL, changed capacity and confirmed task creation) on a disposable database without fallback. Review actual responses; a regex match is only a smoke check. Live network DNS resolution failed in the build environment before authentication; browser navigation to localhost was blocked by environment policy. Neither live LLM nor full browser workflow is certified. The 24 local/mocked tests passed. See TEST_RESULTS.txt.

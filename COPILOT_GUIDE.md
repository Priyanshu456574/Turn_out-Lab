# Turnout Lab — Growth Copilot: evaluator demo and test guide

## Run locally

Extract ZIP, open Terminal in the extracted folder. Python 3.10+; standard library only. Run `python3 server.py`, open http://localhost:8000, select AI analyst. Local calculation mode works without credentials. It is a bounded, rule-based parser over live data, not a general-purpose AI or a substitute for the evaluated LLM. The original synthetic workbook is preserved; source.json is its parsed representation.

For real open-ended AI, create a Gemini API key in Google AI Studio, then in the same terminal:

```bash
export AI_API_KEY='YOUR_KEY'
export AI_MODEL='gemini-2.5-flash'
python3 server.py
```

For another OpenAI-compatible provider set AI_BASE_URL and AI_MODEL accordingly. Never share the key. If your provider fails, the UI labels the fallback as local mode. Model availability, network, billing/quota and credentials must be confirmed on your machine. No live model call was completed in the automated tests; the live attempt failed at DNS resolution.

## What changed

- Every question refreshes saved plan, observations, tasks and the historical snapshot. Follow-ups carry previous user/assistant messages to the LLM (last 12 messages); local mode carries campaign, scope and metric. Chat context is session-local and cleared on reload; saved tasks and campaign state survive.
- Analytical functions compute counts/rates and simulate capacity and budget changes; what-if changes do not save automatically. Budget simulation is a linear sensitivity hypothesis, not a learned forecast. The committed forecast uses manually saved assumptions; a separate directional forecast recalculates from saved pilot evidence.
- SQL is isolated in an in-memory database containing deduplicated, date-scoped historical records, with no access to the persistent app database. Stable IDs and latest eligible registration statuses are retained; check_ins includes all attempts, so use verified_attendees for unique visitors. The original workbook stays unchanged.
- Task suggestions get a server-generated proposal ID. Confirming creates a validated, persisted task once; replays and expired proposals are rejected. No autonomous campaign changes or tasks.
- The LLM sees instructions to cite metric/source/date, distinguish assumptions from evidence, and say when data is unavailable. A tool response is evidence, but the LLM can still misinterpret it: verify actual responses.

## Script to demonstrate follow-up behavior

Use April 20, 2025 in historical date selector. Run each question in the same chat session. Expected figures below are from deterministic functions, not recorded live Gemini replies.

| Question | Expected evidence / behavior |
|---|---|
| What is the CPA of Paid Social? | ₹273.53 (₹93,000 / 340 verified campaign attendees) |
| What about College Partnerships instead? | ₹80.52 (₹31,000 / 385) — inherits metric |
| And their show-up rate? | 91.67% (385 / 420) — inherits campaign |
| Can you prove it caused higher attendance? | No; attribution is observational. Propose a controlled pilot. |
| How many confirmed people did not attend? | 575 after festival end |
| How many nonregistrants opted out? | 160 of 700; 540 maximum before other exclusions |
| What is our base case forecast? | 2,422 at ₹285,000; stretch 2,739 at ₹300,000 |
| What if capacity drops to 2400? | Both forecasts capped at 2,400; no saved change |
| Create a task for Campus Squads | Proposal only; confirm to save; replay rejected |
| What is actual venue capacity? | Unknown; 3,000 is an assumption |

Then change capacity to 2300 in Next edition plan, save, and ask forecast again. Both capacity-adjusted forecasts must be 2300. Change back to 3000 before submission. Switch historical date to March 1 and ask “How many unique attendees?” — zero, no future April records. Restore April 20. Enter and save a simulated campaign observation, ask for that bet's performance; response must use saved results and not mistake registrations for arrivals. Reload and confirm saved task is present. Remove demo task if needed.

## Unfamiliar questions: live provider test (still required)

Ask these without using preset prompts. Check the answer with the raw workbook or SQL and do not claim pass until observed:

1. How many distinct people downloaded a brochure but never registered, as of April 20? (319.)
2. Which campaign had the greatest number of cancelled registrations at the selected date? (Compute latest status, do not count history rows.)
3. How many people attended both festival days? (725 distinct people, not admissions.)
4. What was the net spend in March for each channel? (Date-scoped net ledger; compare monthly sums.)
5. Which campaign generated the highest registrations per ₹1,000 spent? (Deterministic ratio; explain denominator.)
6. Change the date to March 1: which of those people ultimately attended? (Cannot use future April outcomes in a March snapshot.)
7. How many more visitors would we expect if Campus Squads budget fell to ₹20,000? (Illustrative sensitivity: 200 fewer base attendees, base demand 2,222, no save.)
8. What is the best campaign to invest the reserve in? (Compare projected efficiency; pilot evidence insufficient for unconditional scaling.)
9. How many students travelled by metro? (Unknown; collect transport survey.)
10. Create an action item based on the preceding finding, with owner and deadline. (Confirm separately; verify task board.)

## If a question cannot be answered

| Gap | Action to make it answerable |
|---|---|
| Actual venue occupancy/throughput | Obtain venue-approved simultaneous occupancy, daily limits, gate scan throughput and schedule; keep separate from assumed two-day unique capacity. |
| Why confirmed students missed event | Collect opt-in post-event survey with structured reasons and optional free text; link to anonymized person ID. |
| Incremental impact of a campaign | Record randomized/matched treatment/control sizes, conversions, verified unique arrivals, dates, spending, opt-outs; calculate rate difference and uncertainty. |
| True marginal CPA or live reserve decision | Track incremental cohorts and spend by period, budget step and test arm; use incremental verified attendance (not attribution alone). |
| Future audience eligibility | Revalidate contact permission, current interest and cross-campaign overlap; never treat non-opt-out as consent. |
| Arbitrary follow-up not parsed locally | Enable real LLM, verify tool call and result. For missing field, request it; for ambiguous scope/date, clarify. |
| Trend forecasting from observations | Pilot records support directional recalibration. Dated cohorts and representative conversion evidence are still needed for a trend forecast. |

## Tests and limits

Run `python3 -m unittest test_core test_copilot test_decisions -v`. 24 tests cover core numbers, three-turn follow-up, historical isolation, arbitrary SQL, missing evidence, what-if, saved changes, task confirmation/replay, and mocked LLM function-call orchestration. Mock tests validate request/response plumbing only, not real model quality. Local mode supports bounded phrasing, not every possible question; live LLM and browser interaction should be tested manually. Existing dashboard is a single-user local prototype; public hosting requires authentication, API rate/cost limits and suitable persistent storage. The committed forecasts remain manual; new pilot inputs produce automated but provisional decisions and directional estimates. No deployment was performed.

Run `python3 live_check.py` with a fresh server-side key to verify real provider responses. It does not silently fall back to local mode.

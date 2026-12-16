# Research step log

## 2026-10-25 — Prediction page implementation
- **Phase:** Prediction interface / integration
- **Status:** Implementation scaffold committed to phase branch; live prediction remains blocked pending verified model and data artifacts.
- **Completed:** Added responsive GitHub Pages frontend, date-selectable published prediction history, JSON schema, inference script, workflow with manual dispatch and scheduled run, and documented acceptance gates.
- **Validation:** Repository was inspected before changes. Existing main branch contained README.md and scripts/fetch_dhan_recent.py only; no trained model, processed feature table, expiry calendar, or workflow was present in the inspected tree.
- **Critical limitation:** A real ExtraTrees forecast cannot be truthfully produced until compatible model/features/expiry-calendar files exist. The interface explicitly reports unavailable rather than fabricate results.
- **Next gate:** Supply/produce compatible model and data artifacts through the research pipeline; run inference and tests; verify GitHub Pages settings and workflow success.


## 2026-10-25 — Restore research-backed ExtraTrees prediction page
- **Phase:** Prediction interface / model integration
- **Status:** Integration staged on `phase-prediction-live-integration`; ready for workflow validation after merge.
- **Finding:** Existing research branch already had the proper `research_core.py` pipeline, leakage-aware `build_pages_forecasts.py`, an 80-record chronological holdout, and a latest forward forecast. The prior main-branch stub did not connect to that pipeline.
- **Correction:** Replaced the placeholder UI with the research-backed date-selectable page and copied the forecast payload, inference/export code, dependencies, processed data, official close/expiry reference files, tests, and research workflow into this integration branch.
- **Latest saved forecast:** As-of 2026-10-21 10:00 IST; target expiry 2026-10-27; direction DOWN; model p_up 0.384781. This is a previously generated record, not a new calculation on 2026-10-25.
- **Acceptance status:** UI/data contract is implemented; full automated run and GitHub Pages deployment still need to pass. Data-quality gate remains BLOCKED; anchor prices are not independently validated. No executable trading strategy is certified.
- **Next:** Merge integration PR, inspect the Actions runs, correct failures, and verify the published Pages URL.


## Automated run 40196840830 — 2026-10-25T13:19:54.501227+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 19; valid minute bars: 882839.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.

## 2026-10-25 — Phase 7: on-demand Dhan-backed inference
- **User clarification:** Predict must refresh the Dhan token, obtain the required NIFTY data through the selected as-of date, fit ExtraTrees and return a fresh result. A saved CSV/JSON lookup does not meet the requirement.
- **Implementation:** Added a FastAPI backend for secure Dhan authentication and historical one-minute data retrieval; data requests are chunked to Dhan's documented 90-day limit and old chunks are cached on the backend. The existing `research_core.py` is reused for minute/day validation, official close reconciliation, expiry-cycle construction, features and the ExtraTrees estimator.
- **Page behavior:** Predict submits a job to the backend and polls the result. It no longer treats the saved forecasts JSON as the click-time result.
- **Security:** Dhan credentials are provisioned as runtime secrets to a Hugging Face Docker Space from GitHub Actions. The public JavaScript receives only the endpoint URL, never credentials.
- **Leakage gates:** The chosen date must be the first session after the prior verified expiry, a valid 10:00–10:03 anchor must exist, training labels must be settled strictly before the selected anchor, and at least 104 eligible training rows and both classes are required.
- **Validation status:** Automated tests and provider deployment are pending. The independent 10:00 anchor/data-quality gate remains blocked, and no options trading strategy is certified.

## 2026-10-25 — Live inference deployment status
- Live inference code merged to `main` in commit `35ebee7d1cd621047d3cf2113803c79f93b36a13`.
- Validation passed before merge and the first main-branch deployment run installed dependencies and passed the backend tests (12 passed).
- First provider deployment attempt failed with `HfHubHTTPError` and HTTP 402 before publishing endpoint config. Current Hugging Face documentation confirms Docker Space CPU-basic requires Pro for individual accounts or Team/Enterprise for organizations.
- Added sanitized stage/status diagnostics and corrected a shadowed stage variable. No secret values or response bodies are logged.
- **Status: BLOCKED awaiting eligible Hugging Face compute or an existing eligible writable Space ID.** The page does not fall back to static records.

## 2026-10-25 — Deployment gate resolved to external service entitlement
- The corrected deployment diagnostic identifies the failing stage as “creating or opening the Hugging Face Docker Space”, HTTP 402; see [Actions run 40199234322](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40199234322).
- Dhan inference logic, existing research-core tests, frontend JavaScript syntax and endpoint-config JSON passed CI. The live service itself was not created, so no end-to-end Dhan request can be run yet.
- **Stop condition:** No further autonomous retries against the same Hugging Face account/plan. Waiting on a writable existing Docker Space or an eligible compute plan is a real external prerequisite.


## 2026-10-25 — Alternative backend assessment
- User approved continuing with a secure alternative backend while retaining GitHub Pages for the UI.
- Current configured Hugging Face deployment was retried after correcting the diagnostic code; run https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40199234322 confirms HTTP 402 at Space creation. Code checks pass, but no server exists to handle a live request.
- Available repository secrets include HF_TOKEN, GOOGLE_API_KEY, and Dhan credentials. No alternate hosting-provider deployment token is configured in the workflow. Google API key alone is not an infrastructure deployment credential.
- **Stop condition:** Do not loop deployments against the same rejected provider. Wait for an existing eligible Space ID or alternate host credentials; then deploy and run a real Dhan end-to-end smoke test.


## 2026-10-25 — Phase 8: GitHub Actions on-demand prediction
- User direction: keep the Pages UI and run Python inference in GitHub Actions when Predict is used; Dhan may be used but credentials must remain protected.
- Architecture: replaced dependency on provisioning a separate API host with a secured GitHub issue request. Pages prepares a prefilled issue link for the chosen date; the user submits it while authenticated. A default-branch Actions workflow admits only OWNER/MEMBER issue authors, validates a strict ISO date title, refreshes Dhan authentication from GitHub Secrets, runs the existing ExtraTrees inference function, and publishes a date-specific JSON result.
- Manual fallback: workflow_dispatch with an as-of date on main.
- Cache: Actions cache restores and saves Dhan minute chunks so old history need not be downloaded on every run. The access token is refreshed for each inference.
- Frontend: Predict prepares the request link and polls the public result file, accepting only a result generated after the click. Failed inference is shown as a failure; stale forecasts are not substituted.
- Files: [Phase 8 plan](../docs/PHASE_8_GITHUB_ACTIONS_PREDICTION.md), [workflow](../.github/workflows/on-demand-prediction.yml), [runner](../scripts/run_live_prediction.py).
- Status: implementation committed on phase/github-actions-on-demand-prediction; automated CI, merge, Actions permissions, Pages publication and live Dhan end-to-end request remain to be verified. No live prediction is claimed yet.
- Research gate: independent 10:00 anchor validation and options/futures P&L including Paytm Money charges, spread and slippage remain BLOCKED.


## 2026-10-25 — Post-merge trigger smoke test
- PR #8 merged in commit db3edc113037ff16f7d21d28a69bcc0e975bae7e; validation run [40200568709](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40200568709) passed research/Dhan tests, Python compilation, JavaScript syntax and workflow YAML parsing.
- PR #10 merged in commit faa2b1291abfee6f6b4a92bd4a902fc204dd5776; validation run [40200737861](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40200737861) passed the same checks. The issue-trigger authorization gate includes OWNER, MEMBER and COLLABORATOR associations and allows reopened requests.
- Created/reopened [test request #9](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/issues/9) for 2026-10-21. At latest inspection, no completion comment or result file was visible. The live Dhan event path is not yet certified; no forecast is claimed.


## 2026-10-25 — Dhan authentication correction and live retry
- Controlled run [40201297978](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40201297978) successfully executed workflow/publish mechanics but correctly produced a failed prediction record because Dhan token refresh returned HTTP 405; no forecast was fabricated.
- Root cause found in code: token generation used GET, while official DhanHQ documentation specifies POST with query parameters. Corrected in `live_api/app.py` commit `ad14c138c91f75ec801bf201e1770271bb2deb6e` and added a mocked regression test in `tests/test_live_api.py` commit `5a5789c9cf8569f7890a2e7e42b5c941641f81dd`.
- The inference runner now exits non-zero when a prediction fails, rather than letting a failed inference appear as a successful Actions step (commit `8a1c1c3659e6c1e37cfca5ffc41fd668094f196f`).
- Retry run [40201653154](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40201653154) is in progress at the latest inspection. Live forecast remains unverified until a successful JSON record appears.
- Cache warning: GitHub Actions cache save denied writable scope. Data cache persistence must be corrected or explicitly marked unavailable; no claim that cache save succeeded.


## 2026-10-25 — First successful fresh Dhan-backed ExtraTrees inference
- Retry run [40201653154](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40201653154) completed successfully after fixing Dhan token generation to POST. It refreshed credentials, fetched 268,510 valid in-session minute bars from 2021-10-26 through 2024-09-20, fit ExtraTrees using 147 completed weekly labels through 2024-09-19, and published `docs/assets/predictions/2024-09-20.json`.
- Result: UP direction; raw ExtraTrees UP score 0.5131; target expiry 2024-09-26; Dhan 10:00 anchor 25,586.7. This is a historical point-in-time research output, not a current signal.
- Temporal checks: training labels stop at 2024-09-19 (before the 2024-09-20 anchor); all 20 model features were available; official close sessions matched 717; verified expiry calendar status is official.
- Gate remains BLOCKED: the Dhan-derived 10:00 anchor has not been independently reconciled, score is not calibrated, and no executable options P&L including Paytm Money charges/spreads/slippage has been validated. Do not treat as a trading recommendation.
- Cache: an earlier run logged a cache-save writable-scope warning. Workflow permissions were amended to include `actions: write` in commit `04f55a01c7ce65b086aa73d82b6bad955b065e05`; persistence must be confirmed on a later run.


## 2026-10-25 — Free GitHub Actions + Pages design selected

- User approved removing Render and using GitHub Actions with Pages.
- Added branch `phase/github-actions-pages-free` with a scheduled weekday 10:30 IST inference workflow, manual dispatch, date-specific/latest JSON publication and UI-only result loading.
- Pages does not hold credentials and no longer asks the user to submit a GitHub Issue in this proposed flow.
- Known platform constraint documented: browser click loads the published result; a fresh private Actions run cannot be securely initiated directly from static Pages without authentication.
- **Phase status:** implementation prepared; validation/merge and live scheduled inference pending.
- **Research status:** not trading-ready; independent anchor reconciliation and executable cost/slippage validation remain open.


## 2026-10-25 — Free Actions + Pages merged and CI checked

- Merged PR #13 (commit `ca5ad434ed0a919495b4897b6e1034a82da257b2`).
- Branch CI and workflow integration checks passed.
- Pages deployment was still in progress at the latest check.
- First fresh Dhan inference/publication/browser acceptance remains pending; the scheduled workflow runs weekdays at 10:30 IST and has a manual dispatch control.
- No trading-readiness upgrade: anchor reconciliation and option-level transaction cost/slippage checks remain BLOCKED.


## 2026-10-25 — Date dispatch and stale-result correction
- **Phase:** Free GitHub Actions + Pages integration
- **Status:** Staged on `fix/date-dispatch-and-failure-publication`; validation pending.
- **Observed run:** Screenshot shows the 2024-06-07 date rejected by the “first session after prior verified expiry” gate; prior expiry reported as 2024-06-06. Gate remains intact pending calendar audit.
- **Changes:** Date form opens Actions workflow for the selected date; publication writes explicit failure status after failed inference to prevent stale predictions appearing fresh.
- **Limit:** User must confirm Run workflow in GitHub; no token is exposed to the static page. Research-only, not trading-cleared.
- **Next:** CI and review of date-specific workflow behavior.


## 2026-10-25 — Historical cutoff 2024-06-07 successfully inferred
- **Phase:** GitHub Actions + Pages historical date inference
- **Run:** [40204498793](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/40204498793), successful retry; all inference, cache-save, and publication steps passed.
- **Published artifact:** [2024-06-07.json](../docs/assets/predictions/2024-06-07.json).
- **Output:** UP; raw ExtraTrees UP score 0.547499; target expiry 2024-06-13; anchor 22,978.3; 132 eligible training rows, last expiry label 2024-06-06; 20/20 features; 241,516 Dhan minute bars through 15:29 IST on the historical date.
- **Date validation:** The date passed the strict first-session-after-prior-expiry check on the successful retry. The earlier failure was not reproduced; its precise cause is unresolved.
- **Interpretation:** Features are constructed using the 10:00 anchor and pre-anchor data; data_through records overall retrieval coverage, not the feature cutoff. Nevertheless, the 10:00 anchor is not independently reconciled, and the model score is not calibrated probability or options profit.
- **Status:** Inference/publication gate PASSED for this historical date. Research/trading-readiness gate remains BLOCKED pending anchor reconciliation, walk-forward validation and instrument-level costs/slippage.


## 2026-10-25 — Pages redirect loop correction
- **Finding:** The live page redirected to GitHub Actions because its submit handler was hardcoded to navigate to the workflow URL, even though a successful date-specific JSON existed.
- **Fix:** Restore intended behavior: load published JSON in-page; do not redirect on date selection. Only show a manual workflow hint if the result is unavailable. Add JS cache-busting.
- **Date result:** 2024-06-07 published record is status=succeeded, direction UP, raw score 0.547499, target expiry 2024-06-13. Data-quality status remains BLOCKED.
- **Status:** Correction committed directly to main; deployment validation pending.


## 2026-10-25 — All-date calendar/session validation fix
- **Issue:** Calendar validation used Dhan-derived daily sessions, coupling exchange-calendar truth to provider data coverage and potentially falsely rejecting dates across the historical range.
- **Method change:** Resolve the next NSE session from official daily-session dates after the preceding verified expiry. Keep Dhan minute-bar requirements separate: missing 10:00 anchor or expiry bars must still fail safely with a data-coverage error.
- **Regression tests:** Add tests that 2026-05-06 is the next official session after 2026-05-05, independent of Dhan bar presence, and that an empty official calendar fails closed.
- **Status:** Fix staged on `fix/official-session-calendar-validation`; CI and review pending. Trading gate remains blocked for anchor/cost validation.


## 2026-10-25 — Selected-date Dhan cache refresh
- **Trigger:** Manual inference for 2026-08-05 failed because no valid 10:00–10:03 IST anchor bar was found.
- **Hypothesis:** A previously cached 90-day chunk may be incomplete and cache-first logic would preserve that gap. Not yet confirmed; the rerun will distinguish cache staleness from provider absence.
- **Change:** Refresh the 90-day chunk containing the requested cutoff on every inference; all other chunks remain cached. Add regression test to ensure the selected date's chunk bypasses cache.
- **Research integrity:** Do not substitute daily close or fabricated price for the 10:00 anchor. Missing bar remains a hard gate.
- **Status:** Staged on `fix/refresh-selected-date-data-cache`; CI pending.


## 2026-10-25 — PR #16 merged; post-merge prediction still pending
- PR #16 merged as `c81a3c5e1bc9a6021c530ebdf691313acbd8c80a`; automated `test` and `validate` checks passed.
- Selected date 2026-08-05 currently has only a failed-status JSON; there is no fresh prediction generated after the cache-refresh change yet.
- A separate legacy `Deploy Live Dhan ExtraTrees API` workflow failed at the external Docker Space deploy step. It is outside the selected static Pages architecture and does not prove the Pages predictor failed.
- Status: code-level test PASSED; end-to-end selected-date cache refresh and anchor acquisition PENDING; no trading inference claim.


## 2026-10-25 — Targeted one-day retry for selected-session data
- **Question:** Does Dhan omit the 2026-08-05 anchor because of large-chunk response coverage, or is the data genuinely unavailable/invalid?
- **Method:** Alongside the normal cached/chunked history fetch, request only the selected session once; normalize/validate and deduplicate the combined bars. If anchor remains missing, report aggregate timestamp diagnostics only.
- **Hypothesis test:** Targeted request returns bars absent from broad request => broad response/cache coverage problem. Targeted request also lacks bars => investigate Dhan response/instrument/time conversion and free-source cross-checks. No inference from fabricated or silently substituted anchors.
- **Status:** Staged on `fix/target-date-intraday-diagnostic-retry`; CI pending.


## Automated run 40675278048 — 2026-10-28T10:53:00.782564+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 19; valid minute bars: 883964.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## Automated run 41145607225 — 2026-10-30T23:42:37.852823+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 19; valid minute bars: 884714.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## 2026-10-31 — BUP-01 C1 resumed; offline tests pass but Dhan profile gate blocks data
- Re-read the C1 plan, status, source register, feasibility audit, README and error/research logs before resuming.
- Confirmed the offline authorised-source audit workflow [41181684637](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41181684637) passed all steps, but no authorised local official-weight archive was present.
- Confirmed the Dhan preflight workflow [41181684573](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41181684573) passed its nine mocked response tests. Live profile returned HTTP 401; no scrip-master/equity history/intraday request was reached. The workflow-level green status must not be mistaken for data-gate success.
- Confirmed shared token-refresh PR #28 has passing mocked Actions checks, but remains draft/open and unmerged. Main's scheduled helper is therefore not considered fixed.
- Re-audited the CC BY 4.0 membership candidate: 83 NIFTY50 interval rows/82 symbols; 93 sampled month-15 membership cardinalities from 2018-01 to 2025-09 equal 50. Source ends 2025-09 and has no numerical index weights. Quarterly ownership disclosures do not equal official IWF.
- C1 remains blocked; no panel, stock model, forecast or trading result has been generated. Next gate is Dhan profile/account entitlement plus separately authorised point-in-time numerical weights and current membership.

2026-10-31 — Dhan profile request aligned with v2 docs; authentication remains blocked

- Dhan v2 documentation confirms token generation uses POST with client ID, PIN and TOTP query parameters; profile validation is a GET using the access-token header only; profile returns dataPlan and tokenValidity. Data APIs require a separate subscription. Source: https://dhanhq.co/docs/v2/authentication/.
- Updated BUP-01 profile preflight to use only the documented access-token header; retained client-id for market-data calls. Added regression test. Latest run [41181948126](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41181948126): 10/10 offline tests pass.
- Live token endpoint returned HTTP 200 but no accessToken field (only message/status keys); fallback token returned HTTP 401 on profile. No security master, daily history or intraday equity calls were reached.
- C1 remains blocked on valid Dhan authentication and the independent official historical free-float weight/membership gates. No stock panel/model/forecast was built.

2026-10-31 — PR #28 review state updated

- After its mocked Actions checks passed, PR #28 was marked ready for review. GitHub reports `mergeable_state=dirty`, so it was not merged. No direct main-branch bypass was used.

2026-10-31 — Additional public NIFTY weight-source sweep

- Searched public Hugging Face, GitHub and Figshare candidates. The 216-snapshot HF weights dataset (2008-01 to 2025-08) is CC BY-NC-SA 4.0 and includes static-between-snapshot/estimated-gap assumptions; not accepted for the trading workflow without separate permission and validation.
- GitHub alternatives surfaced were binary/equal-weight membership approximations or best-effort circular/EOD reconstructions, not official numeric IWF series; NSE redistribution terms remain a blocker.
- Added the source-by-source decision to research/constituent_weekly/DATA_SOURCE_REGISTER.md. No dataset was ingested and no model work was performed.


## 2026-10-31 — Dhan authentication retry after shared-helper correction

- Corrected `scripts/refresh_dhan_token.py` on the C1 branch to use POST with query parameters, reject line breaks, mask the ephemeral token and export only through `GITHUB_ENV`. Added mocked regression tests and wired the helper/test paths into the C1 Dhan workflow.
- The BUP-01 preflight already used POST; its request shape was retained. This avoids conflating the shared-helper defect with the independent live-account authentication failure.
- Actions run [41182555655](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41182555655): all steps passed, including 10/10 offline tests. Live token endpoint returned HTTP 200 but only `message` and `status` keys; no access token was returned. The fallback profile request returned HTTP 401. No security master, daily bars or intraday bars were queried.
- Added safe provider-error categorisation (category only; no provider message text) and a regression test. A subsequent run is pending/in progress at the time of this log update; its result must be checked before closing this diagnostic.
- C1 remains BLOCKED. The token endpoint's HTTP 200 is not authentication success. Do not infer the token secret values or expose them. Next gate is to classify Dhan's authentication response safely, then request user-owned secret correction only if the provider confirms an invalid/mismatched credential.


## 2026-10-31 — Dhan authentication succeeded; constituent coverage partially verified

- Follow-up Actions run [41182679514](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41182679514) completed successfully. The fresh TOTP request returned a valid access token; the profile authenticated (HTTP 200); the Data API plan is active; all 5/5 current scrip-master probe symbols resolved.
- Historical daily probe passed with 22 bars for 2018-01-01 to 2018-02-01. Historical one-minute probes passed for all 5 symbols on 2022-10-31 (374 bars each, including the 10:00 anchor and 15:25–15:29 close window).
- Recent-session probe on 2026-10-30 returned 359 bars per symbol and 10:00 anchors, but no 15:25–15:29 bars; targeted close-window requests returned empty arrays (0/5). Overall status remains PARTIAL_OR_BLOCKED; do not treat the recent session as complete.
- Offline Dhan tests: 11 passed. No credentials, token values, raw bars, prices or security IDs were stored.
- A one-date follow-up probe for 2026-10-29 has been committed and its Actions run is pending/in progress; this will distinguish a date-specific gap from a recent-history limitation. C1 remains blocked pending point-in-time weights, current membership, identifier/corporate-action history and full coverage validation.


## 2026-10-31 — Follow-up date probe inconclusive; Dhan workflow hardened

- The 2026-10-30 preflight result remains the verified successful run: fresh TOTP token, profile HTTP 200, active Data API plan, 5/5 current symbols resolved, 22 historical daily bars, and 5/5 historical intraday windows on 2022-10-31. The 2026-10-30 recent-session sample had 10:00 anchors but no 15:25–15:29 close bars (0/5).
- Follow-up run [41182764467](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41182764467) attempted the 2026-10-29 probe but could not obtain a fresh token (HTTP 200 without accessToken); fallback profile returned HTTP 401. No price endpoints were called. This run is INCONCLUSIVE, not evidence that 2026-10-29 bars are unavailable.
- Hardened workflow so pull-request checks run offline tests only, Dhan calls are serialized, and editing the workflow file alone does not consume another TOTP token. Offline tests passed 11/11 on the last live preflight.
- Dhan official guidance states access tokens are valid for 24 hours, API-key/secret authentication is the intended automation route, and at most five active tokens may be retained simultaneously. Avoid repeated token-generation loops. Sources: https://dhanhq.co/docs/v2/authentication/ and https://dhan.co/support/platforms/dhanhq-api/how-many-access-tokens-can-i-generate-for-my-dhan-account/.
- C1 remains BLOCKED: recent-session close coverage and point-in-time index data/rights gates remain unresolved. No constituent model or trading result exists.

## 2026-10-31 — BUP-01 continuation
- User approved continuation. Reviewed C1 status, preflight JSON, source register, plan, operating rules, workflow and available logs.
- Official NIFTY methodology confirms that index weights use free-float IWF and that IWF excludes specified strategic holdings beyond simple promoter/public ownership summaries.
- NSE website terms restrict automated collection and copying/reuse of site content; automated NSE collection remains disabled pending an applicable permission/licence determination.
- Dhan v2 documents up to five years of intraday history for active instruments and a maximum 90-day request window; inactive/delisted coverage is not guaranteed.
- No additional token refresh or data request was made. C1 remains blocked; C2 remains gated. Only visible decisions are logged; no private reasoning or secrets are stored.

## 2026-10-31 — BUP-01 point-in-time membership reconstruction
- Reviewed CC BY 4.0 dataset `aditya-jha/nse-historical-membership`; extracted NIFTY 50 interval subset (83 rows; upstream blob `519a9232e125cc044580ec7b90ef5c18475b4f0f`). Added attribution/provenance file and project CSV. Dataset's numeric `weightage` column is blank.
- Checked official NSE Indices press release dated 2026-02-23: no NIFTY 50 change effective 2026-03-30. Checked official 2026-08-10 release: WIPRO excluded and BSE included effective 2026-09-30 after 2026-09-29 close. Applied this correction to project interval data.
- Local check using half-open validity intervals yielded 50 unique members for all 103 month-end snapshots 2018-04-30 through 2026-10-31. Added regression tests and machine-readable audit. This does not validate every historical event independently; source docs flag pre-2018 drift, so confirmatory use starts 2018-04.
- Additional sources: Tipsheet says member-level monthly weights extend back to Jan 2008 but derive from NSE monthly weightage reports and preserve upstream terms; Hugging Face weights are CC BY-NC-SA non-commercial; other open GitHub files are binary/equal-weight approximations. No compliant free official IWF source established.
- Identified official NSE Indices data subscription (historical constituent names, identifiers, market caps, weights and prices) as the clear permissioned route; licensing enquiry at indices@nse.co.in.
- **Phase decision:** membership sub-gate PASS WITH LIMITATIONS; overall C1 BLOCKED on exact historical IWF, security IDs/corporate actions and full constituent intraday/close coverage. No model training.

## 2026-10-31 — Membership audit tests and workflow added
- Added an offline-only GitHub Actions workflow for the CC BY 4.0 NIFTY50 membership subset. It runs on membership/test changes and supports manual `workflow_dispatch`; no network market-data or Dhan auth calls are included.
- Added a test asserting machine-audit consistency and kept the overall C1 state BLOCKED pending licensed numerical IWF, security identity/corporate actions and full stock-bar coverage.
- The workflow was committed to the phase branch. Its Actions execution result is not yet independently confirmed in this log update; do not report the GitHub Actions tests as passed until the run is inspected.


## 2026-10-31 — Recovery audit after ChatGPT conversation transport failure
- Reconciled the interrupted conversation against GitHub rather than replaying prior updates. The latest main-branch README and BUP-01 C1 branch status were inspected; no assumption was made that the visible repeated “Updating … JSON” messages represented committed writes.
- Verified membership workflow run [41185169548](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41185169548) directly: completed / success; all six membership integrity tests passed.
- Resolved stale log wording: the earlier note saying workflow execution was unconfirmed is superseded by the verified successful run. Membership sub-gate = PASS WITH LIMITATIONS; overall C1 = BLOCKED; C2 remains gated.
- No new Dhan authentication, market-data request, model fit, strategy test or duplicated membership update was initiated during recovery.
- Next permitted work is a bounded evidence audit for exact licensed historical IWF, security-ID/ISIN and corporate-action mappings, and full-universe constituent intraday plus expiry-close coverage. Do not fabricate weights, scrape NSE without permission, or build C2 before these gates pass.


## 2026-10-31 — Bounded public-source audit after recovery
- Rechecked official and open sources for the remaining C1 blockers. NSE Indices' data-subscription page explicitly offers constituent identifiers, market capitalisation, weights and prices under licensing; this is the exact official data class required. Contact: indices@nse.co.in. Source: https://www.nseindia.com/static/nse-indices/index-data-subscription.
- NSE's NIFTY 50 page confirms free-float methodology (since 2009) and exposes current constituents/factsheets, but a current constituent list does not replace a historical point-in-time IWF series. Source: https://www.nseindia.com/static/products-services/indices-nifty50-index.
- Dhan v2 documents five years of minute candles for active instruments and a maximum 90-day request window. It does not promise inactive/delisted instrument history; the repository's five-symbol probe remains sample-only. Source: https://dhanhq.co/docs/v2/historical-data/.
- Found a Hugging Face historical weight dataset with CC BY-NC-SA 4.0 licence and monthly coverage 2008-01 to 2025-08. Non-commercial terms make it unsuitable as a default input to a trading workflow without explicit licence review/permission. Source: https://huggingface.co/datasets/AMP4010/Historical_Nifty_50_Constituent_Weights_20Y.
- Found a public GitHub historical constituent dataset that explicitly describes its weights as equal-weighted or binary approximations, not official index weights. It cannot satisfy exact IWF reconstruction. Source: https://github.com/vishalvx/nifty-indices-datasets.
- **Decision:** free-source search has not established a rights-compatible, official, numerical historical IWF plus full identity/corporate-action series. Do not substitute equal weights, approximate weights or ownership roll-ups. C1 remains BLOCKED; no C2 panel/model or strategy. Continue only if an appropriately licensed dataset/permission is available or another rights-compatible source is verified.


## 2026-10-31 — Dhan-first continuation approved
- User confirmed “Dhan” as the available data route. Updated C1 direction to use the existing Dhan Data API subscription as primary source for constituent price data.
- Next work is a cache-first, bounded Dhan security-ID and historical coverage inventory for the point-in-time constituent universe, explicitly testing delisted/inactive instruments, forecast-time anchors and expiry-close windows. Authentication calls must be serialized; avoid repeated TOTP refreshes.
- Clarification preserved: Dhan price access does not prove availability of official historical free-float IWF. We keep exact weights and security/corporate-action mapping as independent gates; C1 remains blocked and C2 remains gated.

## 2026-10-31 — Full-universe Dhan security-master audit code and offline validation
- Extended scripts/constituent_weekly/dhan_equity_preflight.py to derive active current constituents and all historical tradable aliases from the CC BY 4.0 membership ledger, then resolve them against the current Dhan scrip master without persisting security IDs.
- Added checks for the 2026-10-31 current universe (50 tradable names; BSE included, WIPRO excluded) and historical aliases (including TATAMOTORS/TMPV); DUMMYTATAM remains excluded from tradable resolution. Current-master presence is explicitly not represented as proof of historic/delisted security-ID coverage.
- Updated the status renderer to report current-universe and historical-symbol resolution counts separately from the five-symbol price probe.
- PR validation run [41223379333](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41223379333) completed SUCCESS; test log confirms 13 passed in 2.37s. Live Dhan step was skipped by the PR safety guard. No new market-data calls were made.
- Next live gate: manually dispatch .github/workflows/constituent-weekly-c1-dhan.yml on phase/constituent-weekly-outcomes-c1-data; this is the existing secret-backed workflow and should run only after the code review test passed. Latest successful live probe remains 41182679514 (five symbols only, partial recent expiry-close coverage).
- Overall C1 remains BLOCKED; no C2 panel/model or trading strategy is authorised.

## 2026-10-31 — Live Dhan full-universe scrip-master audit and expiry-close probe
- Protected live workflow [41224048773](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41224048773) completed SUCCESS. Offline validation: 13 tests passed. TOTP refresh returned an access token (length only logged), profile succeeded, Data API plan active.
- Current active NIFTY 50 symbols: **50/50** resolve in the current Dhan scrip master.
- Historical tradable membership symbols/aliases: **79/84** resolve in the current master. Five absent current-master names: HDFC, JPASSOCIAT, MCDOWELL-N, RANBAXY, TATAMOTORS. These are unresolved current-master identifiers; they must be mapped using dated corporate-action/successor/security-ID records. Do not infer historical Dhan price unavailability solely from absence in today's master.
- Dhan historical daily probe: 22 bars for RELIANCE, 2018-01-01 through 2018-02-01. Five sample stocks passed 2022-10-31 minute-data checks: 374 bars each, 10:00 anchor and 15:25–15:29 close window.
- For 2026-10-29, all five sample stocks returned 359 minute bars and a valid 10:00 anchor but stopped at 15:14 IST. Targeted 15:20–15:30 requests returned empty arrays for all five; expiry-close pass **0/5**. This is the immediate data blocker for leakage-safe weekly-expiry outcome labels.
- The workflow's diagnostic commit step was corrected to commit the sanitized JSON/status before pushing; latest sanitized report is committed in C1 branch. No raw bars, prices, security IDs or credentials are persisted.
- Decision: current symbol resolution sub-gate PASS (50/50); historical symbol resolution PARTIAL (79/84); sample historical OHLCV PASS for 2022; recent close-bar sub-gate FAIL/PARTIAL (0/5). Overall C1 remains BLOCKED; C2 not authorised.

## 2026-10-31 — Live Dhan full-universe resolution and bounded price probes

- User asked that the live C1 Dhan workflow be run autonomously. Triggered the protected workflow through the existing push event on the C1 branch; no credential values were requested or exposed.
- Successful live run [41223795394](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41223795394) authenticated with a fresh TOTP token, confirmed profile HTTP 200 and active Data API plan, and passed 13/13 offline response-validation tests.
- Current Dhan scrip-master resolution: **50/50** active NIFTY 50 symbols. Historical membership aliases: **79/84** found in the current master. This does not prove historical security-ID validity for removed/delisted instruments; the five unresolved aliases are not named in the job log.
- Five-stock historical daily probe: 22 bars for 2018-01-01 to 2018-02-01. Five-stock one-minute probe: 5/5 passed for 2022-10-31, including 10:00 and 15:25–15:29 windows. Recent 2026-10-29 probe: 10:00 anchors present, but 15:25–15:29 bars absent for all five; targeted close-window requests empty (0/5).
- A later authentication-only retry [41223923790](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41223923790) received HTTP 200 without an access-token field; the configured fallback token failed profile authentication (HTTP 401). No scrip-master or price requests occurred in that attempt. The sanitized response-shape diagnostics are stored in research/constituent_weekly/C1_DHAN_LAST_ATTEMPT.json.
- Diagnosed the workflow persistence defect: staging generated reports before git pull --rebase --autostash caused the autostash to reapply them unstaged, while the workflow pushed without recommitting. Corrected the workflow to commit diagnostics before rebasing, and verified the new commit path in run [41223923790](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction) (workflow SUCCESS, despite its market-data auth gate being blocked).
- Reconstructed and committed the sanitized result from the successful run logs, explicitly recording that this was reconstructed because the earlier workflow revision failed to persist it. C1 status and report are updated in branch commits e2db6de9fafc6b7d986924f44688bbcc1322ada2 and ac7b63a9207a8ad04383d1a3594f7651c7042430.
- C1 remains BLOCKED. No bulk 50-stock OHLCV download, point-in-time weight validation, panel, model, forecast, or strategy was produced. C2 remains gated.

## 2026-10-31 — Successful Dhan rerun with diagnostics persistence verified

- After correcting the workflow commit sequence, fresh-token run [41224048773](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41224048773) completed SUCCESS.
- The live result again confirmed profile HTTP 200, active Data API plan, current-universe resolution 50/50 and historical aliases 79/84. The five-stock daily and 2022 intraday probes passed; the 2026-10-29 recent expiry-close probe remained 0/5.
- The workflow committed the sanitized JSON and status successfully as commit d5a82d8, confirming the autostash persistence defect is corrected.
- C1 status now points to run 41224048773. The previous auth-only failure is preserved separately in C1_DHAN_LAST_ATTEMPT.json and does not supersede this later successful run.



## 2026-11-01 — User-approved expiry proxy and weight-source acquisition

- User directed that the absence of 15:25–15:29 candles should not block C1; use the latest available candle at or before 15:15 IST as expiry proxy. Implemented the 15:00–15:14 timestamp window; record the actual timestamp and state that it is a proxy rather than the 15:30 exchange close.
- Live protected Action [41247509692](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41247509692) completed SUCCESS. Dhan TOTP refresh/profile/data plan passed; current active symbols 50/50; historical aliases 79/84; five-symbol/two-date anchor/expiry proxy checks 10/10 passed, with last available candle timestamp 15:14 IST. Daily history probe 22 bars. No raw market data, price bars, security IDs or credentials persisted.
- HDFC Ltd legacy-security-ID probe passed on 2022-10-31 and 2023-06-30 (2/2). This verifies those two samples only; it does not establish every historical date. JPASSOCIAT, RANBAXY and MCDOWELL-N appear only before the 2018-04 confirmatory start in the membership ledger; TATAMOTORS/TMPV remains an explicitly dated corporate-action alias requiring a price adjustment/identity rule.
- Acquired and cached third-party historical weights: 216 rows, 100 ticker columns, 2008-01-31 to 2025-08-31; max absolute row-sum deviation 4.263256414560601e-14; SHA-256 3a3441a997b64a54363b38ebc02807e82cc0e0affd2efda147d1b7758a0b10cb. Dataset is CC BY-NC-SA 4.0, non-commercial only; source method includes estimated/extrapolated event weights and no coverage after 2025-08-31. Not accepted as official complete IWF.
- Official NSE reports archive route identified for monthly weightage cross-check. No automatic scraping pending NSE terms/licence determination. 2025-09 onward weights remain missing.
- Branch contains expiry proxy logic, a cache-first weight fetcher/auditor, regression tests, licence and symbol-provenance files. C1 remains NOT PASSED; C2 remains gated pending weights, historical identifiers/actions, full constituent OHLCV coverage and basket/index reconciliation.

## 2026-11-01 — Final C1 status-renderer and validation confirmation

- Updated the status renderer to print the user-approved 15:15 proxy rule, observed 15:14 sample timestamps, 2/2 historic HDFC legacy probes, cached weights details and the non-commercial licence. The previous renderer displayed the obsolete targeted 15:25 close test; that status-reporting mismatch is corrected.
- Replaced deprecated pandas DataFrame.applymap validation with NumPy finite/range checks and added regression coverage for non-finite, negative and over-100 weights.
- Follow-up Actions run [41247674443](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41247674443) completed SUCCESS: **18 tests passed in 1.87s**. It revalidated the cached 216-row weight file and committed updated diagnostics/status.
- Official NSE search also found the historical weightage report selector in the All Reports archive. An NSE Market Pulse October 2025 publication shows sector aggregates for September 2025; that is not a substitute for individual constituent weights. No direct licensed daily constituent-weight extract beyond August 2025 is accepted yet.
- C1 remains NOT PASSED: 50/50 active current symbols and 79/84 historical aliases matched; HDFC legacy sample 2/2; 10/10 expiry proxy sample checks; historical weight cache valid through 2025-08-31 only. Full stock OHLCV and index reconciliation remain outstanding.


## 2026-11-01 — C1 free-source intraday coverage audit
- User said “Ok proceed” to resume BUP-01 C1.
- Reviewed the current C1 branch status/plan, prior data-source and rights decisions, Dhan preflight evidence and the main README/research/error/conversation logs.
- Updated the pre-registered plan to v1.1 so both constituent and NIFTY index targets use the user-approved 15:15 proxy (latest 1-minute bar timestamped 15:00–15:14); the official 15:30 close is a separate sensitivity.
- Searched additional free sources. The gsidhu public GitHub minute archive had files for 47/50 NIFTY 50 members on 2022-11-03 and 2022-11-04; DIVISLAB, SBILIFE and APOLLOHOSP were missing. For five sampled stocks and the NIFTY index on 2022-11-03, 10:00–10:03 anchor rows and the 15:14 bar were present.
- The source README claims MIT but the fork and upstream root have no LICENSE file, so the data were not imported. The 2024–2026 F&O dataset limits use to research/education and excludes commercial redistribution; the large HF candidate has no licence verified; DataPointX downloads remain closed pending licensing.
- Dhan documentation confirms five years of intraday history for active instruments, 90-day request windows and daily history from instrument inception; inactive/delisted-minute coverage remains unproven.
- C1 remains NOT PASSED / rights-and-coverage blocked; C2 remains gated. No model or forecast was generated. See research/constituent_weekly/C1_PUBLIC_INTRADAY_SOURCE_AUDIT.md.


## 2026-11-01 — C1 workflow regression and correction
- The source-audit workflow on the updated C1 branch passed in run 41249370606.
- The separate plan-governance workflow failed in run 41249370561 because `validate_plan.py` required a hard-coded plan version 1.0 after the registered protocol was amended to v1.1.
- Corrected the validator to parse declared version/history and assert expiry-proxy consistency; added a regression test. No empirical C1 results or data were changed.
- C1 remains blocked; C2 is gated.


## 2026-11-01 — Second governance-validator correction
- Actions run 41249450033 identified that the initial regex fix still had over-escaped metacharacters and failed to read the v1.1 plan header.
- Replaced the regex with direct line extraction, numeric version validation and matching history check. No empirical data or model results were touched.
- New workflow run must confirm C0 plan validation and regression tests before considering this CI defect closed.


## 2026-11-01 — Full-universe Dhan probe and weight snapshot
- The full point-in-time active NIFTY 50 Dhan probe passed 50/50 on 2026-10-29 in Actions run [41249642409](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41249642409). Security IDs resolved 50/50; all 50 had valid 10:00–10:03 anchor bars, 15:14 proxy, 359 session bars and OHLCV invariants. This is a single-session data-quality probe, not a weekly-expiry label panel.
- Found a 50-stock official weight snapshot in the NSE Indices March 2026 whitepaper (Exhibit 26, as of 2026-02-27). Transcribed 50 weights to data/constituent_weekly/nifty50_official_weights_2026-02-27.csv; rounded values sum 100.02% and are not normalised. It is a one-date cross-check only.
- Discovered HF original xxparthparekhxx/indian-stock-market-minute-data (MIT tag, ~10.5GB 1m from 2022–2026, daily 2000–2026). Dataset card states research/backtesting only and not primary live trading; exact underlying source/provenance is unverified. It remains exploratory; no 10.5GB bulk download performed yet.
- Governance validator errors E0037/E0038 confirmed resolved by push run 41249521876; four governance tests passed. C1 source-audit run 41249642494 passed.
- C1 remains NOT PASSED: official point-in-time time-series weights, historic constituent price history/corporate actions, and basket-to-index reconciliation remain incomplete. No modeling.


## 2026-11-01 — Official monthly weight archive and terms gate
- Located the official NSE Indices monthly "Market Capitalisation, Weightage, Beta" ZIP family. Independent docs report 159 monthly files from June 2013 onward and independent public code documents the `mcwb_{mon}{yy}.zip` filename pattern.
- Reviewed NSE research data sharing policy and Nifty Indices site terms. Historical reports/index data are listed in the research/analysis data basket, but automated extraction/collection requires express written consent under the site terms. The precise permissions for automated caching and research leading to personal trading are not resolved.
- No monthly ZIP file was fetched, parsed or cached in this step. Added the official archive terms audit; C1 remains rights/coverage blocked and C2 gated.


## 2026-11-01 — 90-day Dhan test regression and correction
- Added a three-symbol 90-day Dhan intraday range probe to establish realistic historical response volume and coverage before bulk backfill.
- Initial CI revealed a missing NumPy import in the new QA helper: 2 tests failed, 19 passed. Added the module import; correction is under validation in run 41250690640.
- No live API requests were reached in the failing runs. The range-coverage result remains pending.


## 2026-11-01 — Dhan historical-window validation and auth handling
- Confirmed Dhan's 90-day request cap by running a 90-day intraday history sample from 2022-10-03 through 2022-12-30 for RELIANCE, TCS and INFY. The final validated result in Actions run 41250854958 was 3/3 PASS, each with 22,918 bars, 61 regular sessions, 61/61 sessions with the 10:00–10:03 anchor and 15:00–15:14 expiry proxy, zero duplicate timestamps and valid OHLCV. Diwali Muhurat 2022-10-24 is correctly excluded from daytime coverage because it was an evening-only special session.
- A later full 50-stock 90-day request did not execute because a TOTP auth response contained no access token and the fallback token was rejected with HTTP 401 (run 41251079084). The preceding fresh-token run 41251003359 passed 50/50 one-day coverage and 3/3 sample 90-day checks.
- Added one bounded TOTP retry after the next code window, fixed newline validation, and created C1_DHAN_LAST_SUCCESS.json to preserve the prior passing diagnostics separately from the latest attempt. Live re-validation run 41251346795 is pending at this log timestamp.
- No raw prices are stored in the public GitHub repo. The full 50-stock/90-day test is one bounded coverage probe, not a five-year panel.


## 2026-11-01 — Full NIFTY 50 90-day minute coverage result
- Successful Dhan workflow [41251346795](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41251346795): fresh TOTP auth; 23 offline tests passed; 50/50 point-in-time current constituents resolved and passed for 2026-06-29–2026-09-26.
- Per symbol: 23,414 bars, 64 regular sessions, 64/64 anchor sessions, 64/64 expiry-proxy sessions; 0 missing anchor or expiry sessions; 0 duplicate timestamps; OHLCV invariants passed. Aggregate count: 1,170,700 rows. No raw price data committed.
- Added C1_DHAN_90D_RANGE_VALIDATION.md and updated phase status/source audit. E0041 (special session misclassification), E0042 (transient Dhan TOTP response) and E0043 (newline validation) are resolved with code/test fixes; latest run succeeded.
- C1 remains NOT PASSED: only one recent quarter validated; full five-year point-in-time constituent coverage, inactive/legacy security identities, minute corporate-action basis, official weights and index reconstruction are still gated.


## 2026-11-01 — Historical 2022 full-basket Dhan pass
- Run [41251808946](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41251808946) succeeded: 24 offline tests, fresh Dhan auth/profile, point-in-time 2022-10-03 member list, 50/50 security IDs, 50/50 bars QA.
- Window 2022-10-03–2022-12-30: 61 regular sessions per member; all 61/61 sessions contain the 10:00–10:03 anchor and 15:00–15:14 expiry-proxy bar; zero duplicate timestamps and all OHLCV invariants pass. Aggregate rows 1,146,180.
- HDFC Ltd legacy ID 1330 and period-specific TATAMOTORS→TMPV security ID mapping were included. No stitching across the 2025 demerger.
- This is the second full 90-day basket window alongside 2026Q3; it does not prove uninterrupted 5-year coverage. C1 remains NOT PASSED; no modeling.


## 2026-11-01 — Five-year-edge QA investigation
- First 2021-11-01–2022-01-29 full basket returned 50/50 security IDs and 1,233,597 bars, but all 50 failed strict QA because of one shared missing anchor and OHLCV invariant failures on 48 names.
- Cross-checked NSE circular NSE/CMTR/50050: 2021-11-04 Muhurat normal-market session was 18:15–19:15, not daytime. The validator was also checking all bars, including bars after 15:30.
- Corrected checker to exclude special Muhurat dates from regular-session coverage and validate OHLCV only on 09:15–15:30 rows, with per-date / invalid-row diagnostics. Added regression tests.
- New push run 41252703953 is validating the corrected pipeline; no conclusion on oldest-edge pass until complete.


## Phase 3 official-source reconciliation — 2026-11-01T10:47:54.221186+00:00
- Status: BLOCKED
- Counts: {"candidate_expiries_checked": 402, "contract_unverified_expiries": 0, "contract_verified_expiries": 402, "daily_source_rows_compared": 1908, "daily_source_rows_expected": 1908, "daily_source_rows_missing_official_close": 0, "expiry_source_errors": 0, "minute_vs_official_abs_difference_max_points": 200.70000000000073, "minute_vs_official_abs_difference_median_points": 8.200000000000728, "minute_vs_official_abs_difference_p95_points": 32.397499999997834, "minute_vs_official_close_abs_difference_max_points": 200.70000000000073, "minute_vs_official_close_abs_difference_median_points": 8.200000000000728, "minute_vs_official_close_abs_difference_p95_points": 32.397499999997834, "minute_vs_official_close_mismatches_over_1_point": 1719, "minute_vs_official_close_rows_compared": 1908, "minute_vs_official_high_abs_difference_max_points": 229.85000000000036, "minute_vs_official_high_abs_difference_median_points": 0.049999999999272404, "minute_vs_official_high_abs_difference_p95_points": 2.1825000000009753, "minute_vs_official_high_mismatches_over_1_point": 197, "minute_vs_official_high_rows_compared": 1908, "minute_vs_official_low_abs_difference_max_points": 79.09000000000015, "minute_vs_official_low_abs_difference_median_points": 0.049999999999272404, "minute_vs_official_low_abs_difference_p95_points": 1.6000000000015462, "minute_vs_official_low_mismatches_over_1_point": 185, "minute_vs_official_low_rows_compared": 1908, "minute_vs_official_mismatches_over_1_point": 1719, "minute_vs_official_open_abs_difference_max_points": 105.84999999999854, "minute_vs_official_open_abs_difference_median_points": 0.0, "minute_vs_official_open_abs_difference_p95_points": 8.864999999998313, "minute_vs_official_open_mismatches_over_1_point": 590, "minute_vs_official_open_rows_compared": 1908, "minute_vs_official_within_1_point": 189, "official_daily_rows": 1918}
- Errors: Minute-archive daily closes differ from official NSE closes by more than one index point.
- Detailed outputs: data/reconciliation/

 
## 2026-11-02 — BUP-01 C2/C3/C3-X and economic gate checkpoint

- C2 [run 41398864378](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41398864378) passed all 15 steps and formal acceptance: 258/258 NIFTY labels, 258 eligible cycles, 12,807 constituent-cycle rows, 61 symbols, zero duplicate stock-cycle/index-cycle keys.
- C3 [run 41401986460](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41401986460), attempt 2, completed. It generated 7,512 OOF stock predictions over 154 cycles; the untouched holdout has 52 cycles/2,583 observations. Holdout accuracy: momentum 50.52%, logistic 48.12%, ExtraTrees 48.51%, HistGradientBoosting 46.69%. Logistic minus momentum cycle-macro accuracy was −2.37 pp; four-cycle bootstrap 95% CI [−10.04, +4.29] pp. Mean holdout return rank IC was −0.0193. No stock model selected.
- Separate C3-X v1.4 run on 51 NIFTY holdout cycles: OOF logistic meta-model accuracy 50.98%, balanced accuracy 53.45%, ROC-AUC 48.68%; accuracy advantage to lag direction +1.96 pp with four-cycle bootstrap 95% interval [−25.49, +25.49] pp. Exploratory and inconclusive; not combined with C3.
- C1 remains PARTIAL due unresolved historical identity and 711 member-event candidates requiring independent corporate-action review. User-authorised progression does not make C1 a pass.
- C4 confirmatory remains GATED. C5 is BLOCKED / NOT RUN because no reliable predictive edge or instrument specification is available. Paytm Money date-effective costs, spreads, slippage, fills and net P&L are not tested.
- C6 manuscript and independent arithmetic summary audit are on phase/constituent-weekly-outcomes-c6-audit.


## 2026-11-02 — BUP-01 final phase gates

- C4 workflow 41411507365 passed its fail-closed check; confirmatory aggregation remains gated by partial C1.
- C5 workflow 41410573458 passed its fail-closed check; economic testing remains blocked because no accepted signal or instrument specification exists.
- C6 workflow 41411057657 passed the sanitised arithmetic and manuscript/figure audit. C6 status is PASS WITH LIMITATIONS, not raw-data re-performance or external human review.
- Main README now links C4/C5/C6 phase reports. Operating rules remain in docs/RESEARCH_OPERATING_RULES.md. No strategy or live signal is validated.


## 2026-11-02 — C6 summary status consistency verified

The C6 JSON status was corrected from AUDIT_PENDING to AUDIT_PASS_WITH_LIMITATIONS to match C6_STATUS.md and C6_AUDIT_REPORT.md. The independent audit script now asserts the status. Follow-up run [41419571678](https://github.com/VCR-TRADING-RESEARCH/NIFTY-Prediction/actions/runs/41419571678) passed all checks. No results changed.


## Automated run 41830518138 — 2026-11-04T12:37:37.509615+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 20; valid minute bars: 885839.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## Automated run 43018234696 — 2026-11-11T12:14:20.846211+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 20; valid minute bars: 887339.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## Phase 3 official-source reconciliation — 2026-12-01T21:52:51.561346+00:00
- Status: BLOCKED
- Counts: {"candidate_expiries_checked": 402, "contract_unverified_expiries": 0, "contract_verified_expiries": 402, "daily_source_rows_compared": 1908, "daily_source_rows_expected": 1908, "daily_source_rows_missing_official_close": 0, "expiry_source_errors": 0, "minute_vs_official_abs_difference_max_points": 200.70000000000073, "minute_vs_official_abs_difference_median_points": 8.200000000000728, "minute_vs_official_abs_difference_p95_points": 32.397499999997834, "minute_vs_official_close_abs_difference_max_points": 200.70000000000073, "minute_vs_official_close_abs_difference_median_points": 8.200000000000728, "minute_vs_official_close_abs_difference_p95_points": 32.397499999997834, "minute_vs_official_close_mismatches_over_1_point": 1719, "minute_vs_official_close_rows_compared": 1908, "minute_vs_official_high_abs_difference_max_points": 229.85000000000036, "minute_vs_official_high_abs_difference_median_points": 0.049999999999272404, "minute_vs_official_high_abs_difference_p95_points": 2.1825000000009753, "minute_vs_official_high_mismatches_over_1_point": 197, "minute_vs_official_high_rows_compared": 1908, "minute_vs_official_low_abs_difference_max_points": 79.09000000000015, "minute_vs_official_low_abs_difference_median_points": 0.049999999999272404, "minute_vs_official_low_abs_difference_p95_points": 1.6000000000015462, "minute_vs_official_low_mismatches_over_1_point": 185, "minute_vs_official_low_rows_compared": 1908, "minute_vs_official_mismatches_over_1_point": 1719, "minute_vs_official_open_abs_difference_max_points": 105.84999999999854, "minute_vs_official_open_abs_difference_median_points": 0.0, "minute_vs_official_open_abs_difference_p95_points": 8.864999999998313, "minute_vs_official_open_mismatches_over_1_point": 590, "minute_vs_official_open_rows_compared": 1908, "minute_vs_official_within_1_point": 189, "official_daily_rows": 1918}
- Errors: Minute-archive daily closes differ from official NSE closes by more than one index point.
- Detailed outputs: data/reconciliation/


## Automated run 47034615364 — 2026-12-03T04:24:33.597537+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 21; valid minute bars: 892589.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## Automated run 48374301793 — 2026-12-09T18:31:52.570247+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 21; valid minute bars: 894464.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.


## Automated run 49835476965 — 2026-12-16T15:42:22.524082+00:00
- Status: pipeline completed; empirical findings remain exploratory until calendar and instrument-cost gates pass.
- Source files read: 21; valid minute bars: 896339.
- Weekly labels: 398; binary rows: 398; feature-complete rows: 398.
- Development rows / held-out rows: 318 / 80.
- Development-selected model: extra_trees.
- Calendar gate: OFFICIAL_EXPIRY_AND_EOD_CLOSE; ANCHOR_SOURCE_PROVISIONAL — The 10:00 anchor remains minute-archive-derived and independently unvalidated; executable contract-level performance is not tested.
- Usable trading strategy: NOT VALIDATED. No verified historical futures/options fills, contract-specific price series, dated Paytm Money cost schedule and bid-ask/slippage data have been joined. Spot-direction classification is not executable P&L.
- Artifacts: data/processed/weekly_labels_features.csv, research/results/holdout_metrics.csv, research/results/summary.json and the associated plots.

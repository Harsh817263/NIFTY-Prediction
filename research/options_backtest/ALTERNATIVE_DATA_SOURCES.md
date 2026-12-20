# Options research — alternative historical data source assessment

**Reviewed:** 2026-12-20  
**Purpose:** identify lawful, reproducible routes to fill the current 2021–2026 intraday options gap. This is a source-screening note, not a data-quality pass or a strategy result.

## Current baseline

The existing `rissin/nse-options-intraday` intraday archive covers 2024-10-01 through 2026-07-21 only. Its audited NIFTY intraday partition has 124,458,249 rows, 52.84% zero-volume bars, 35 negative-volume rows, and no bid/ask or IV fields. The full 2021–2026 intraday coverage gate remains failed. See `DATA_AUDIT_REPORT.md`.

## New candidate sources

### 1. TradeMarkk — India Index & Options 1-minute

- Dataset: https://huggingface.co/datasets/thetrademarkk/india-index-options-1m
- Published scope: NIFTY/BANKNIFTY/SENSEX spot and options, approximately 2021–2026; 377M rows / approximately 4 GB total.
- Published NIFTY layout: `index/NIFTY.parquet` and `options/NIFTY/{EXPIRY}.parquet`.
- Published fields include timestamp, OHLC, volume, open interest, trading_day, symbol, and option strike/type/expiry.
- Dataset card declares **CC-BY-NC-4.0**. This is non-commercial; do not use for commercial deployment or redistribute raw data. Review attribution and licence terms before ingestion.
- Dataset card warns that option coverage is partial and illiquid/far strikes may be absent.
- **Status: CANDIDATE — NOT AUDITED.** The NIFTY spot partition is 8.38 MB; its file revision is pinned to `92e0288` and its published SHA-256 is recorded in the audit script. A diagnostic script now downloads this exact file and compares the first 10:00–10:03 IST bar open by session against the primary minute archive. The workflow treats this as continue-on-error diagnostic output, not as an official source pass. The options partitions' completeness, contract coverage, timestamp quality, source lineage, and row-level tradability remain unaudited.

### 2. Zenodo — NIFTY spot, futures and options 1-minute (2017–2020)

- Record: https://zenodo.org/records/10899828
- Published scope: NIFTY spot, futures and options, one-minute trade data for 2017–2020; approximately 320.9 MB.
- Published option fields include option type, strike, trade date/time, OHLC and volume; futures files are also described.
- **Status: CANDIDATE — NOT AUDITED.** It may provide pre-2021 context, but it does not alone fill the 2021–2026 period. Verify archive integrity, contract identifiers, expiry mapping, and licence before use.

### 3. OptionVault — NSE cash, futures and options

- Repository: https://github.com/QuantDev-stack/OptionVault
- Published scope: 1-minute/1-second Indian market data, 300+ GB; NSE cash and futures from 2018, NSE options from 2018, plus tick and Level-2 data.
- The repository advertises an MIT licence for its code, but says the complete 300+ GB dataset is available only to licensed users; the README notes commercial datasets require licensing. Do not infer that the MIT code licence grants rights to the underlying market data.
- **Status: CANDIDATE — NOT AUDITED.** Potentially useful because it advertises NIFTY futures volume/OI and option Greeks, but paid access, 300+ GB size, data provenance, and dataset licence need review before use.

### 4. Existing rissin archive

- Dataset: https://huggingface.co/datasets/rissin/nse-options-intraday
- Keep as the recent intraday source candidate (2024-10 onward), not as evidence for the missing earlier intraday years. Its published licence is `other`; no redistribution or commercial use should be assumed.

## Required acceptance checks before any candidate can enter a backtest

1. Pin an immutable dataset revision and record source URL, licence, retrieval timestamp, file hashes, and exact file list.
2. Audit date/expiry/strike/option-type coverage by year and expiry; detect missing sessions and missing strikes.
3. Validate timestamps, timezone, duplicate keys, OHLC consistency, volume/OI anomalies, and zero-volume/stale bars.
4. Join option bars to synchronized NIFTY spot and NIFTY futures bars; independently validate the 10:00 anchor and futures VWAP inputs. The new `scripts/audit_trademarkk_anchor.py` provides only the first bounded spot-anchor diagnostic; its result must be inspected before any status change.
5. Never use zero-volume bars as executable fills. Require conservative next-bar or quote-based fills and explicitly model spread, slippage, lot sizes, and dated fees.
6. Keep source-level development/validation/holdout periods disjoint. Do not use this source screening to tune strategy rules.
7. If IV and bid/ask are absent, label reconstructed Greeks and OHLC fills as approximations; they cannot pass execution-fidelity validation.

## Current code blocker

The repository's `.github/workflows/options-exploratory-backtest.yml` references `scripts/exploratory_positional_backtest.py` and `tests/test_exploratory_positional_backtest.py`, but both paths currently return 404 on the default branch. The workflow therefore is not a runnable backtest pipeline. Do not interpret its existence as completed code or successful validation.

## Decision

The best low-cost next experiment is a bounded, non-commercial audit of TradeMarkk's NIFTY spot/options partitions, alongside the existing rissin overlap, after pinning the revision and confirming licence compliance. The Zenodo archive is a separate candidate for older years. None of these candidates currently passes the source, execution, or profitability gates. No strategy is approved.

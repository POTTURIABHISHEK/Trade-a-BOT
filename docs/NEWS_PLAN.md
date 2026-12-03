# News segment: plan

Written 1 Dec 2026, before any result. Owner (1 Dec): build the news segment; it may play a key role in decisions.
Owner's choices: test with **GDELT history + live collection**; sources = the 8 media RSS feeds, RBI + SEBI RSS,
global cues, and any news linked to the market or to a stock/contract we hold; the tool should **take the news as
designed and show what it took and how it scored**, so we can see whether it works.

## What is built first (live, transparent)

- `src/abhi_trader/sources/news_feeds.py`: reads RSS feeds (GET, no key, titles and links only, personal use). Every
  headline is saved once with the time the tool first saw it (`first_seen`, so nothing from the future is used),
  its source, a score from -1 to +1, **the exact words that gave the score**, and **why it is relevant** (tags:
  `market`, `nifty`, `stock:<SYMBOL>`, `position`, `official`, `global`).
- Feeds that answered on 1 Dec 2026: ET Markets, ET Stocks, Mint markets, NDTV Profit (Feedburner), BusinessLine
  markets, Business Standard markets, Google News (Sensex/Nifty; global markets), RBI press releases, SEBI.
- Global cues start as headlines (Google News: GIFT Nifty, US/Asian markets, crude, rupee). Numeric cues (index
  levels) need a source whose terms allow it: not chosen yet.
- `tools/news_check.py` (Live Day Check option 10, and the Live Paper Day runner at each checkpoint): collects, then
  shows the **news tone** since the previous close, the counts of positive / negative / neutral headlines, and the
  strongest headlines with their words and tags. Each view is saved to `data/news_live/news_views.csv` with the
  time, so it can be scored against the day's real nature later.

## How news is used until it passes

As the owner asked, the news view is taken and shown every day and saved beside the day's call. **It does not change
a day call or a situation** until the test below passes (owner's standing rule: never attach an unclear strategy).

**Exception, the Gemini news veto (owner, 3 Dec 2026):** news may BLOCK a new paper entry, never make one.
- Trigger (free, no AI): `src/abhi_trader/news/news_triggers.py`. Market: a relevant headline since the previous close
  naming a high-impact event (crash, rate hike, war, tariff, SEBI order, ...) with strong wording (score +-0.5) or
  from an official feed. Share: a headline about that share in 30 days naming a serious event (fraud, default, SEBI
  order, auditor quits, pledge invoked, ...). **No trigger: Gemini is not asked, no cost, nothing blocked.**
- On a trigger, `analyse_news.py` asks Gemini (`gemini-3.5-flash-lite`, Google Search) to check it on authorised
  sites only (`config/authorised_sources.toml`). Code keeps only listed sources that Google really read, and marks an
  event AUTHENTIC only with one official source or two different press outlets.
- Veto: an AUTHENTIC, HIGH-impact event against the entry blocks it. F&O (Live Paper Day, 15:05): a sold put spread
  is blocked by negative news, a sold call spread by positive news, a condor by either. Long term: the share is
  skipped and the next candidate is bought (only for buys in the last 7 days). Gemini slow, down or garbled: nothing
  is blocked. Every question and answer is saved in `data/news_live/gemini_checks.csv`.

## Test (does news help?)

1. **History (GDELT):** a daily news tone for Indian market coverage, 2022-2026, from GDELT's public API (one request
   per 5 seconds). Questions, fixed now: (a) does the overnight tone (previous 15:30 to 9:00) predict the day's nature
   better than the pre-open loop's 53.7-56.1%? (b) on in-day call days, does tone agree / disagree change how often the
   call is right? (c) on situation days, do trades on strongly opposite-tone days lose more? Development 2022-2024,
   final 2025-26 once.
2. **Live:** the saved news views are scored against each day's real nature after 60 trading days.
News enters decisions only if a question passes on both the history final and the live record.

## History test, fixed in detail (1 Dec 2026, before any GDELT result)

Data: GDELT hourly average tone for "(sensex OR nifty)" (`tools/gdelt_news_history.py`). An hour with tone exactly 0
is treated as "no coverage" and left out. Overnight tone for day D = mean tone from 15:30 India time of the previous
trading day to 09:00 on D. Its z-score uses the previous 60 trading days' overnight tones only.
Development: 2022-2024; final: 2025 - 26 Nov 2026, once. `tools/news_history_test.py` writes `docs/NEWS_HISTORY_TEST.md`.

- **Q1 pre-open direction:** z >= +0.5 calls UP, z <= -0.5 calls DOWN, else no call; right = NIFTY's close on D is on
  the called side of the previous close. **Pass:** on the final period, 30%+ of days called, 60%+ right, and at least
  5 points above "always UP" on the same days.
- **Q2 in-day call:** tone from 09:15 to the in-day call's checkpoint (round C0 calls). Agree = tone sign matches the
  call. **Pass:** in both periods, calls that agree are right at least 5 points more often than calls that disagree,
  with 20+ disagreeing calls.
- **Q3 situations:** the bullish naked put 1% below (real prices). **Pass:** skipping trades whose overnight
  tone z is -1.0 or lower raises the profit in both periods.
News enters decisions only for a question that passes, and only after the live record agrees.

## News -> stock check (added 1 Dec 2026, owner: news suggests stocks, never the final condition)

`tools/news_stocks.py` (Live Day Check option 11; Live Paper Day at each checkpoint):
STEP 1 news: a stock among the 48 large NIFTY shares with 2+ headlines since the previous close and average score
+-0.5 or beyond (fixed aliases; at most 5 bullish and 5 bearish). STEP 2 day: does its side agree with today's in-day
call? STEP 3 situation: is a tested, usable stock rule card (buy / short) attached? **TRADE only if all three agree;
otherwise WATCH.** No stock situation has passed a test, so today every candidate is WATCH. Each candidate is recorded
once a day with its price when found and at the close (Live Paper Day), in `data/news_live/news_candidates.csv`.
**Test (after 40+ candidates on days where the call agrees):** do agreeing candidates move their news side by the close
more than 55% of the time, by more than the 0.13% round-trip cost on average? Only then is a stock situation built and
tested on that record.

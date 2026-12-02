# Factor test 1: weekend gap, share strength, daily price range (PROPOSED, 1 Dec 2026, not approved)

The owner said "approve day checks": write the test rules before results. **No result of this test exists yet.**
Question: using only what was known before, does a factor tell us anything about the rest of the day? This is not a
strategy and reports no profit, win rate or ROI.

## Years
- **Find:** 2017 to 2021. **Check:** 2022 to 2024 (only for what passes). **2025 and 2026 stay unopened.**
- NIFTY's trend results for 2022-2024 have been seen in earlier work, so the check years are not completely fresh.
- **Already looked at:** how often large gaps followed weekends and holidays, and whether the day continued after a
  weekend gap (2017-2024, `DAY_NATURE_CHECKLIST.md`). Anything about F1a is marked "seen before".

## Step 0: is the NIFTY opening price usable?
The outcomes start at NIFTY's open, taken from a saved index file whose opens were never checked. For every day of
2017-2024, compare its opening gap with the opening gap of the NIFTYBEES fund in NSE's official daily files. **If
they differ by more than 0.5 points on more than 3% of days, stop** and get NSE's own index files first. This only
shows agreement with a fund that follows the index; it is not proof.

**Step 0 result, 1 Dec 2026: FAILED as written.** The gaps differ by more than 0.5 points on 936 of 1,975 days
(47.4%). **The test is stopped here until the open is checked.**
An extra comparison, made **after** that result and not part of the pass rule, used the middle opening gap of the 50
most traded EQ shares in NSE's files (funds left out): the index differs from it by more than 0.5 points on about 3%
of days (correlation 0.96; 5% in 2020, 9% in 2024), the fund on 45% (correlation 0.16). This suggests the fund was a
poor reference, but shares are not the index. **Proposed:** compare with NSE's own historical index files. Replacing
the reference or the limit needs the owner's approval.

**Definitions made exact on 1 Dec, while building the day segments (no outcome seen):** for "previous range", the
normal range is of the 20 sessions **before** the previous session, and "narrow" is smaller than each of the 6 before
it. For "stretch", the 20-day average and normal range **include** the previous session, and the normal range is turned
into index points using the previous close. The segment counts (`DAY_SEGMENTS.md`) have now been seen.

## What is measured after the factor is known (9:15 onwards)
1. **Direction:** share of days NIFTY closed above its open. Also shown: average open-to-close move.
2. **Size of movement:** the day's (high minus low) divided by the open, then divided by the normal range of the
   previous 20 days. Dividing by it means a factor must add something beyond "recent days were big".

## The factors (fixed; not adjusted after results)
"Range" = (high minus low) / close. "Normal range" = average range of the previous 20 sessions.

| Code | Factor | Groups | Known |
|---|---|---|---|
| F1a | Time closed | one night; normal weekend; weekday holiday | Day before |
| F1b | NIFTY opening gap from the previous close | up 0.5% or more; down 0.5% or more; neither | At 9:15 |
| F2 | Share strength, previous session: of the 500 EQ shares with the highest traded value that day, the part that closed above NSE's previous close | broad up 65% or more; broad down 35% or less; mixed | Day before |
| F3a | Previous session's range | narrow (smallest of the last 7); wide (1.5 times normal or more); neither. A day that is both counts as neither | Day before |
| F3b | Stretch: previous close minus its 20-day average, in normal-range points | stretched up (+2 or more); stretched down (-2 or less); neither | Day before |

Weekend special sessions are not test days. The 500 shares are chosen again each day from that day's file, so shares
later removed from the market are included.

## Pass marks
Each group is compared with **all other days** of the same factor. "Neither" and "mixed" groups are shown but cannot
pass. That leaves 10 groups x 2 outcomes = **20 questions**; some may look good by luck.

| | Direction | Size of movement |
|---|---|---|
| Find: difference at least | 8 percentage points | 15% |
| Find: same way in | 4 of 5 years | 4 of 5 years |
| Find: days in the group | 100 or more | 100 or more |
| Find: luck check | beats 990 of 1,000 | beats 990 of 1,000 |
| Check: same way, difference at least | 5 points | 10% |
| Check: same way in | 2 of 3 years | 2 of 3 years |
| Check: days in the group | 50 or more | 50 or more |

For direction, the average open-to-close move must also differ the same way, in both periods.
**Luck check:** within each year the group labels are slid together by a random number of days (at least 10, wrapping
round), with a fixed seed. The real difference, whichever way it points, must be larger than in 990 of 1,000 slides.

## After the result
- A factor that passes **direction** may be proposed as one extra confirmation. Its trade rule gets a new written plan.
  The 1-minute share prices start in 2022, so a trade test would reuse the check years: it would **not** be fresh
  proof, and practice trading would still be needed.
- A factor that passes **size** may help decide when to skip, or how far to set exits. It says nothing about
  direction, and its use also needs its own written test.
- A factor that fails is recorded and not used. No mark is lowered.
- Predicting something does not mean it covers trading costs.

# IPO analysis

Rules: `docs/IPO_ANALYSIS_PLAN.md`. Start with **IPO Analysis.bat** in the project folder.

| File | What it does |
|---|---|
| `fetch_prospectus.py` | Saves one prospectus from a SEBI, NSE or BSE link, or from a saved file |
| `read_prospectus.py` | Reads the PDF and points to pages, likely lines and warning words |
| `ipo_checks.py` | The fixed checks and the APPLY or DENY decision (not yet tested on past IPOs) |
| `ipo_scorecard.py` | The 100-point scorecard: Excellent to Worst, APPLY or AVOID, pros and cons, for the dashboard |
| `analyse_ipo.py` | The steps, the figure sheet, the report and the scorecard (choice 3) |
| `ipo_ai_review.py` | Gemini reads each IPO's official document and scores the judgement points (quotes checked), the live check and the plain-words verdict |
| `ipo_track_record.py` | Records each verdict at close and its listing-day prices from NSE's daily file |

Each company gets a folder in `data/ipo/`: `prospectus.pdf`, `source.json`, `where_to_look.md`, `figures.toml`,
`analysis_report.md`, `scorecard.toml`. All ratings go to `data/ipo/ratings.json`.

Needs the `pypdf` package. The scorecard ratings show on the dashboard's New IPOs screen.

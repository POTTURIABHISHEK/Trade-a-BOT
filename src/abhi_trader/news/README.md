# news

Collects news, checks it and decides when AI is needed.

| File | What it does |
|---|---|
| `watch_news.py` | Reads the approved news feeds all day and night (settings: `config/news_watch.toml`), saves each headline once, and writes a status file the System screen reads |
| `check_authenticity.py` | Authorised sources only; authentic = an official source or two different press outlets |
| `news_triggers.py` | Decides (free, no AI) when headlines are high impact enough to ask Gemini |
| `analyse_news.py` | Asks Gemini only on a trigger, checks the answer, and gives the veto on new entries |

# ai

The only door to the AI service: Google Gemini (owner, 3 Dec 2026; OpenAI removed). Used only for news and for
complex cases where a decision is needed, only when a high-impact trigger fires, and only from authorised sources
(`config/authorised_sources.toml`). It can block a new paper entry (veto); it can never make one.

| File | What it does |
|---|---|
| `gemini_gateway.py` | Sends requests to Gemini (with Google Search) with the time limit, daily count and key handling |
| `answer_formats.py` | Defines the exact shape an AI answer must have, and checks every source |

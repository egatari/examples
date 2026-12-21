# AGENTS.md — Egatari samples

Rules for anyone, human or AI agent, changing this repository. What the samples are is in [README.md](README.md).

- Each sample is a working folder under `lessons/<name>/` (or `books/`): `deck.html`, `narration.md`, `egatari.json`, `sample.json` (the request shown in Studio), `scripts/` and `data/`. Built files (`.ega.html`) are never committed; releases (`samples-vX.Y.Z`, with `SHA256SUMS`) are built from `main` with the newest Egatari Studio by the maintainer.
- `npx egatari build` and `ids` write ids into the working folder. Build a copy if the folder is someone else's work in progress. Run the quality check on the working folder (`npx egatari@0.7.x check lessons/<name>/deck.html`), not on a built file.
- Numbers on slides come only from what the author wrote or from the sample's scripts (`scripts/`, run with uv) writing `data/*.json`; never invent them in a plan.
- Names are fictional and look fictional: "A City", "A Foods", "B Trading". A plausible coined name can be a real one. Say when numbers are fictional. No learner data, even fictional-looking, unless marked as fictional.
- Before using public material, read the site's terms of use and record the source and terms in the sample's `SOURCE.md`; some public sites forbid reuse.
- Audio uses the voices bob and alice only. A misread word is fixed first by keeping the kanji, writing katakana or adding a word before it; a reading in hiragana is the last resort (it can break the accent).
- Wording follows Egatari Studio's glossary (`docs/terms.md`); keep established technical terms. One meaning keeps one colour across slides.
- Commit messages end with `Co-Authored-By:` lines only; no links to AI sessions or to private trackers.

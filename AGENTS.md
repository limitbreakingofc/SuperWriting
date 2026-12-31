# AGENTS.md

SuperWriting is one writing suite with six specialized skills. Route each task to its owner:

- **Mandatory final gate:** every text delivered by any AI using SuperWriting (including short notes, local fixes, titles, hooks, scripts, descriptions, and diagnosis prose with quoted source protected) always passes through `human-writing/SKILL.md` before delivery, even when clean. It edits only for a nameable gain and returns clean text unchanged; other skills never re-humanize. Without `human-writing`, declare the limitation and do not mark output compliant.
- **Clear public language:** natural, human, simple, and direct, like good journalists and speakers: subject and fact early, who does what, common words, sentences sized to the idea, hard terms explained, and consequences stated plainly. Clarity is neither coldness nor podium rhetoric; no jargon, ornament, fabricated slang, or borrowed emotion. Examples calibrate judgment; do not pile up quotations or turn them into templates.
- **Audio order:** `human-writing` always runs first (steps 1, 2, 3, 5; skip visual), then `spoken-writing/SKILL.md` reusing the inventory. Any later wording change beyond speakable form returns to `human-writing`, then `spoken-writing`.
- **Routing:**
  - `human-writing/SKILL.md`: humanize, remove AI traits, organize visual reading layout, or diagnose AI patterns without rewriting.
  - `super-writing/SKILL.md`: general writing, rewriting, copy, journalism, SEO, voice calibration, or independent review.
  - `spoken-writing/SKILL.md`: adapt already-humanized text for listening, narration, or TTS (Google, ElevenLabs, Muse).
  - `script-structure/SKILL.md`: script core idea, skeleton, block order, cycles, and closing.
  - `hook-writing/SKILL.md`: create, compare, diagnose hooks, or select faithful transcript openings.
  - `super-writing-video/SKILL.md`: YouTube packaging, director/narration pairs, and teleprompter pages.
- **Mixed requests:** carry original source, constraints, inventory, and approved draft across steps; skip approved work, never the final `human-writing` pass; verify against original source. A read-aloud script chains `script-structure` -> `hook-writing` -> `human-writing` -> `spoken-writing`.
- **Maintenance:** edit shared files at their targets, keep per-skill graph data local, run `python3 super-writing/scripts/ci_check.py --with-sibling --strict-version` (all six folders present), and package with `python3 tools/empacotar.py DESTINATION.zip`.

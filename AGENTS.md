# AGENTS.md

SuperWriting is one writing infrastructure with specialized parts inside it, not separate projects. Route each task to the part that owns it.

**Mandatory final gate:** every text written, posted, or delivered by any AI using SuperWriting — including a short note, a local correction, a title, a hook, a script, a description, and a diagnosis — always passes through `human-writing` before delivery, even when it looks clean. No text leaves without that pass. It revises and improves only where there is a nameable gain and returns already-clean text unchanged; the other parts never re-humanize. Without `human-writing` installed, declare the limitation and do not present the output as compliant. For audio, that same pass comes before `spoken-writing`; any later wording change beyond speakable form returns to `human-writing`, then to `spoken-writing` again.

For humanizing text, removing AI traits, organizing visual layout for reading, or diagnosing AI patterns without rewriting, follow `human-writing/SKILL.md`: inventory first (`short`, `standard`, `audit` with JSON, or `diagnostic` mode), then word choice, sentence rhythm, and visual organization only in what is free, under one global five-question gate, and a final whole-text meaning check fixing locally in one pass.

For general writing, rewriting, copy, journalism, or review tasks in this repository, follow `super-writing/SKILL.md`.

For YouTube packaging, director/narration pairs, or teleprompter pages, follow `super-writing-video/SKILL.md` (alongside `super-writing/SKILL.md` when calibrating voice or style).

For adapting text to be heard by a human narrator or a TTS engine, always run `human-writing` first (steps 1, 2, 3, and 5, skipping visual), even when the text looks clean, then follow `spoken-writing/SKILL.md` reusing the inventory: listening contract and spoken inventory first, then orientation, breathing, and speakable word choice, a first-listening check, clean text as the default output, and engine tags only when an engine is named (Google three-route, ElevenLabs, or Muse adapters). `spoken-writing` never runs without the prior `human-writing` pass.

For script structure (core idea, skeleton, block order, cycles, closing), follow `script-structure/SKILL.md`. For selecting a faithful opening from a transcript or creating, comparing, or diagnosing hooks, follow `hook-writing/SKILL.md`. A read-aloud script chains structure, hook, `human-writing`, then `spoken-writing`.

For mixed requests, carry the original source, constraints, inventory and approved draft across steps. Skip work already approved, never the final `human-writing` pass. Verify the result against the original source. A local correction stays local in scope and still passes the final gate. Diagnosis alone ends before rewriting the source; the diagnosis prose itself still passes the gate, with quoted source text protected.

For maintenance, edit shared files at their targets. Keep per-skill graph data local. Run `python3 super-writing/scripts/ci_check.py --with-sibling --strict-version` from the checkout. Use `python3 tools/empacotar.py DESTINATION.zip` for portable packages. Run integration tests with all six directories present.

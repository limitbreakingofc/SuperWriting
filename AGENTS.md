# AGENTS.md

SuperWriting is one writing infrastructure with specialized parts inside it, not separate projects. Route each task to the part that owns it.

For humanizing text, removing AI traits, organizing visual layout for reading, or diagnosing AI patterns without rewriting, follow `human-writing/SKILL.md`: inventory first (`short`, `standard`, `audit` with JSON, or `diagnostic` mode), then word choice, sentence rhythm, and visual organization only in what is free, under one global five-question gate, and a final whole-text meaning check fixing locally in one pass.

For general writing, rewriting, copy, journalism, or review tasks in this repository, follow `super-writing/SKILL.md`.

For YouTube packaging, director/narration pairs, or teleprompter pages, follow `super-writing-video/SKILL.md` (alongside `super-writing/SKILL.md` when calibrating voice or style).

For adapting already revised text to be heard by a human narrator or a TTS engine, follow `spoken-writing/SKILL.md`: listening contract and spoken inventory first, then orientation, breathing, and speakable word choice, a first-listening check, clean text as the default output, and engine tags only when an engine is named (Google three-route, ElevenLabs, or Muse adapters). When text destined for audio still has AI traits, chain `human-writing` (steps 1, 2, 3, and 5, skipping visual) into `spoken-writing` reusing the inventory.

For script structure (core idea, skeleton, block order, cycles, closing), follow `script-structure/SKILL.md`. For creating, comparing, or diagnosing hooks/openings, follow `hook-writing/SKILL.md`. A read-aloud script chains structure, hook, `human-writing`, then `spoken-writing`.

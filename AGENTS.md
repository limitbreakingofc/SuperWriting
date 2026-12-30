# AGENTS.md

SuperWriting is one writing infrastructure with specialized parts inside it, not separate projects. Route each task to the part that owns it.

For humanizing text and removing AI traits, follow `human-writing/SKILL.md`: inventory first (short, standard, or audit mode with JSON, per the router in that file), then word choice, sentence rhythm, and visual organization only in what is free, under one global five-question gate, and a final whole-text meaning check that fixes locally in one pass instead of reopening earlier stages. That part was built from zero piece by piece; its five approved pieces are the inventory, word choice, sentence rhythm, visual organization, and meaning check.

For general writing, rewriting, copy, journalism, or review tasks in this repository, follow `super-writing/SKILL.md`.

For video scripts, retention hooks, YouTube packaging, transcript hook selection, director/narration pairs, or teleprompter pages, follow `super-writing-video/SKILL.md` (alongside `super-writing/SKILL.md` when calibrating voice or style).

For adapting already revised text to be heard by a human narrator or a TTS engine, follow `spoken-writing/SKILL.md`: listening contract and spoken inventory first, then orientation, breathing, and speakable word choice, a first-listening check, clean text as the default output, and engine tags only when an engine is named (Google, ElevenLabs, or Muse adapters). It works on the text the other parts revised; it does not re-humanize.

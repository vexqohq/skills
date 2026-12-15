# Writing references and review

Ask for one or two articles, posts or original samples, and what the user likes about them. Use an existing selected profile when available. Keep each author separate. Treat third-party writing as an editorial reference and preserve the speaker’s own experience and wording. Never assume a reference is the user's personal voice.

For a new profile use the bundled dna-extractor skill. Measure first with its scripts/measure_samples.py, then follow all six analysis passes. Save voice-dna.json, writing-signature.md, measurements and source links in the project workspace. Honor public excerpt boundaries. Avoid copying long passages. Mark unknown traits when evidence is limited.

For each new script and caption use the bundled anti-slop skill. Save the original, audit it before editing, revise structure and rhythm, then vocabulary and facts. Check every number, name, promise and tool action against the source. Run scripts/slop_lint.py on the revised file with --voice pointing to the verified profile path. Review soft hits and fix hard hits in up to three rounds. Report PASS only for an actual successful run with zero hard hits. The checker cannot verify facts or prove human authorship.

When a Python runtime is available, run the bundled scripts from their skill directories. Without code execution, provide an editorial pass and identify measurement and lint as unrun. Do not invent counts or a PASS. Keep validation notes outside the caption or spoken script.

For the approved example, the story is a founder’s experiment. The founder studies a creator's Reels, notices that two standouts show a useful demo and offer a how-to for a comment, then applies that move to the video being watched. The close promises a real resource. This is a structure to test, with no promise of virality.

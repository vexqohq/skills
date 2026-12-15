---
name: anti-slop
description: >-
  Remove signs of AI writing using a deterministic 4-step sequence grounded in
  Wikipedia's "Signs of AI writing" and Pangram's "Comprehensive Guide to
  Spotting AI Writing Patterns", verified by a zero-dependency Python linter.
---

# Anti-Slop

Rewrite any draft so it reads like a human wrote it and passes a deterministic AI-pattern audit.

Never try to fix structure, vocabulary, voice, and facts in one rewrite. Single-pass rewriting drops rules. Follow the exact 4-step sequence below every time.

Sources encoded in `references/patterns.json` and `scripts/slop_lint.py`:
- Wikipedia: Signs of AI writing (`https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing`)
- Pangram: Comprehensive Guide to Spotting AI Writing Patterns (`https://www.pangram.com/blog/comprehensive-guide-to-spotting-ai-writing-patterns`)

## Optional Voice Lock

If `voice-dna.json` (from `dna-extractor`) or `writing-signature.md` exists in the workspace, read it first and pass `--voice voice-dna.json` to `slop_lint.py`. That tells the linter to respect punctuation or habits that genuinely belong to the author (for example, if the author personally uses ellipses or em dashes).

## The Deterministic 4-Step Sequence

### Step 1: Baseline Audit (Run Before Editing)

Save the draft to a file and run the deterministic linter first so you have an exact list of hits:

```bash
python3 scripts/slop_lint.py <draft.md> --json
```

(Add `--voice voice-dna.json` if the author has one.)

### Step 2: Pass 1 — Kill Structural AI Tells and Fix Rhythm

Fix structural patterns by rewriting the sentence from scratch rather than swapping one word for another:

1. **Negative parallelisms (Wikipedia):** Delete `"it's not X, it's Y"`, `"not just X, but Y"`, `"not only X, but also Y"`, `"it's not about X, it's about Y"`. State the actual claim directly.
2. **Copulative avoidance (Wikipedia):** Replace `"serves as"`, `"stands as"`, `"acts as"`, `"boasts"`, `"marks a pivotal"` with plain `"is"`, `"are"`, or `"has"`.
3. **Superficial `-ing` commentary tails (Wikipedia):** Cut tacked-on participial phrases like `"...highlighting its importance"`, `"...underscoring the shift"`, `"...paving the way for"`, `"...fostering innovation"`.
4. **Significance and legacy puffery (Wikipedia):** Remove inflated macro framing (`"a testament to"`, `"in today's fast-paced world"`, `"reshaping the landscape"`, `"game-changer"`, `"revolutionize"`, `"enduring legacy"`).
5. **Rule-of-three triads and monotone rhythm (Wikipedia & Pangram):** Break up synthetic three-adjective stacks (`"fast, reliable, and scalable"`) and uniform sentence lengths. Mix short punches (3 to 8 words) with longer explanatory lines (18 to 30 words).
6. **Chatbot and outline artifacts (Wikipedia & Pangram):** Strip `"let's dive in"`, `"here's the thing"`, `"it's worth noting"`, `"in conclusion"`, `"hope this helps"`, `"challenges and future prospects"`, and rhetorical filler pivots (`"The best part?"`).
7. **Vague attributions (Wikipedia):** Replace `"experts say"`, `"many people believe"`, `"industry observers note"`, `"most people..."` with a specific source or delete the attribution.

### Step 3: Pass 2 — Kill Pangram AI Vocabulary and Verify Facts

1. Replace every flagged AI-heavy noun, verb, adjective, adverb, and phrase from `references/patterns.json` (`delve`, `tapestry`, `landscape`, `meticulously`, `seamlessly`, `crucial`, `pivotal`, `unleash`, `unlock`, `leverage`, `harness`, `multifaceted`, `intricate`, `vibrant`, `navigate`, `foster`, `showcase`, `underscore`, etc.) with plain, concrete words a human would actually say out loud.
2. **Fact diff:** Compare the rewrite line by line against the user's original draft or notes. Delete any number, name, story, claim, or tool detail that was not in the source. Never invent specifics to sound sharper.
3. **Trim ruthlessly:** Delete any line that adds no new information or context.

### Step 4: Deterministic Lint Loop (Do Not Skip)

Re-run the linter on the rewritten file:

```bash
python3 scripts/slop_lint.py <draft.md>
```

- If `HARD` hits > 0 (exit code `1`): fix every hard hit by restructuring the flagged line and re-run. Repeat up to 3 loops until exit code is `0` (`PASS`).
- Review every `SOFT` hit (rhythm uniformity, em-dash density, mild AI vocabulary). Fix the real ones; keep only what is intentionally part of the author's voice.

## Output

Return the final clean text followed by one single status line:

```text
anti-slop: PASS · 0 hard · <n> soft · avg <w>w/sentence (sd <sd>w)
```

No preamble, no changelog, no "Here is your improved version".

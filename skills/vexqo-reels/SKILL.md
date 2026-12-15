---
name: vexqo-reels
description: Turn public research into original Instagram Reel scripts, talking-head demos, animation, thumbnails, captions and useful viewer resources. Use for a whole Reel or a requested production stage.
---

# Research to Reel

Start at the stage the user asked for. Reuse an approved script, take or reference. For a new concept ask for the product, audience, intended action and any video or writing references that would change the creative. Offer the bundled [motion](references/reel-01-motion.jpg) and [cover](references/reel-01-cover.jpg) as optional visual examples.

For new research use the bundled go-viral and instagram-outlier-finder skills. For a rewrite use supplied evidence without new collection. Read [writing.md](references/writing.md) for voice references and the anti-slop pass. Read [production.md](references/production.md) for recording, motion, audio, thumbnails and export.

## Make the story useful

1. Lead with something the viewer can do now. Show one input, the product action and the result.
2. Use a surprising comparison only when the metric and baseline are known. Compare comments with comments. A caption cannot establish a spoken hook or the reason a Reel performed well.
3. Find a repeatable move the viewer could try. If the finding is a format, perform it in this Reel. An effective ending is “So here’s my version. You just saw the demo.” Leave a beat for the viewer to connect it.
4. Choose one ask. For a keyword close, prepare the promised resource first, match it across speech and caption, and hand it to the user for fulfillment. The [example prompt](references/HOW-prompt.txt) can be adapted to a niche. If no follow-up is planned, put the resource in the caption and ask one useful question. Do not invent delivery, reply automation or available links.
5. Deliver ready-to-record speech first, with alternate hooks and stage directions separate. Preserve the actual take in edits and captions. Flag factual conflicts with a possible pickup instead of silently changing a transcript.

A caption can begin with the founder’s goal, explain what they checked, give one concrete observation and frame the Reel as an experiment. End on the same keyword and resource. Use short paragraphs and ordinary words. Keep credits and production notes outside audience copy.

For a reproducible comment comparison, run `python3 scripts/compare.py RUN.json SHORTCODE [SHORTCODE ...]` from this skill directory. It compares a selected detail count, where available, with the median of that creator’s other unique listed Reels. Review flags and sorted inputs. This editorial comparison differs from the outlier finder's dated ranking.

## Deliver the requested stage

Write files in the chosen project workspace. Version revisions. If video tools are available, build the requested edit and inspect it. Otherwise supply the script, timed cues and editable assets that can be created, and identify the missing render capability. Never call a plan a rendered video.

Provide source links, observation date, sample scope, units and any pending recording or fulfillment. Follow the shared usage accounting in go-viral, counting each call once. No Vexqo collection is needed to edit saved material.

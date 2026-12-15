---
name: instagram-outlier-finder
description: Use Vexqo to find Instagram Reel engagement outliers across a creator watchlist, update a simple Google Sheet, and turn promising formats into original brand content ideas.
---

# Instagram Outlier Finder

Start with public Instagram usernames or profile URLs and the user's goal. If `references/watchlist.md` exists in this installation, use it to locate the saved watchlist when the user asks for their usual list. Read the current saved handles before collecting. A supplied list takes precedence. Read [scoring.md](references/scoring.md) before ranking.

## Missing inputs

If the list is unclear, ask whether to use the usual watchlist, a list of public handles or profile links, or a new niche and audience. With only a niche, use the go-viral discovery step or public web search to find and verify relevant creator profiles before looking them up. Clarify which examples are creative references and which accounts to track. Keep one-off discovery separate from saved watchlists and recurring monitoring. Do not write to a Sheet for a one-off scan unless requested.

For fresh lookups use connected Vexqo auth. If it is missing, ask the user to connect via secure settings. Never ask for a key in chat. Check the estimated maximum against the existing budget or ask for one before spending. Skip setup entirely for saved results.


## Collect

For repeat scans, follow [refresh.md](references/refresh.md) and its offline planner. Preserve exact shortcodes, existing history and request budgets. Use the first-scan path below when no history exists.

Reuse saved results unless the user needs a fresh scan. On a fresh scan, make one Instagram call at a time and stop Instagram collection on a rate limit or access restriction. Honor any retry time and leave the remaining rows unchecked. Never switch to a browser to retry a denied request. Reuse verified publication dates by exact shortcode. When the user wants to minimize requests, skip detail lookups unless explicitly requested.

1. Use free `get_account` for current credit costs and limits. If it asks for an account choice, ask the user. Default to one fresh `get_instagram_profile` call per creator with `include=reels`, `limit=24`, `max_age=0`. Reels come back in `posts`. Keep `parts`, `collection`, `source`, `metrics_precision` and credits. Respect the user's budget and request limits. At standard rates the first page costs up to 18 credits per creator. Use the same `username`, `include` and `limit` with `collection.next_cursor` only when the task needs additional coverage and the budget permits it.
2. Track inaccessible profiles, unavailable reel listings and insufficient samples. Continue with the remaining creators when a source failure is isolated. Stop paid collection on account-wide billing or permission errors. Treat each page as a sample and label demo fixtures. A combined first page's `source` can describe the profile part, so use `parts.reels` and `collection.scope` to identify the reel listing.
3. Rank the listings before opening individual reels. For a first pass, verify up to five promising reels with `get_instagram_post` and their returned URLs, within the remaining budget. Prioritize a spread of creators and shapes of engagement. Standard cost is 6 credits per detail. Read dates, counts and captions from detail and show material differences from the listing. Keep the listing score tied to its listing numbers. Check whether paid detail would materially change the answer before requesting more. If asked to read comment text, `include=comments` retrieves a separately billed partial sample. Ranking needs only comment counts.

## Report and adapt

- Show watchlist coverage, date/metric gaps, sample scope, collection time, cache use and actual credits returned. Link each shortlisted reel. Give its likes, comments, creator median, baseline size and multiple. Mark rounded inputs and show the interaction split if comments dominate. Say whether a reel's date was verified and whether its baseline was dated.
- Rank observable interactions. Views, audience reach, conversion and buyer intent cannot be inferred. A post asking people to comment a keyword for a resource can produce a large comment count. Call out the mechanic when the caption or reel shows it. Label link-only, caption-based and video-reviewed observations accurately. A caption cannot establish the opening shot, spoken hook or pacing.
- Look for a mechanism across distinct creators, such as a before-and-after demo or a useful resource tied to a keyword CTA. Cite two or more independent examples before calling it a repeated pattern in the sample. Give promising ideas a separate brand-fit score out of 10 based on audience relevance (4), natural product demonstration (4) and ease of making an original version (2). Keep candidate hooks, demo beats and CTAs original. If the goal is Vexqo awareness, favor a real public-data workflow with a visible result and put the product in the screen recording.
- When a useful angle emerges, give up to three shootable concepts with a hook, demo beats and CTA. Include a verifiable metric for the user's own test when relevant, such as profile visits, tracked link clicks or first lookups. Preserve any requested report format and keep collection and drafting read-only unless the user asks for another action.
- Use the bundled research-visualization skill for fetched results.
- When the user requests Google Sheets or a configured watchlist refresh includes its existing Sheet workflow, follow [sheets.md](references/sheets.md). For an explicit HTML dashboard request, follow [dashboard.md](references/dashboard.md). Use saved data for requested exports of completed scans.

## End each response with usage

When this skill is used, end the final reply with `Vexqo usage this interaction — N credits (≈$X.XX USD equivalent).` Sum `credits.used` from this interaction. Use the user's known pack rate or the [public Starter pack price](https://vexqo.dev/#pricing) divided by its credits, and identify the rate for a positive estimate. Use `0 credits ($0.00 USD)` for edits and exports that only use saved data. If a charge or rate cannot be verified, label that figure unknown. Report any historical run's usage separately. This footer applies only to interactions using this skill.

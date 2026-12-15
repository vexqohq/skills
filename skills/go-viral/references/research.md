# Follow the question across sources

Choose a concrete job and one competing explanation. For a first pass try one broad query, one narrow follow-up, two competing products and a few independent discussions. Stop expanding once the next read cannot change the recommendation. Reuse earlier work when appropriate.

## Demand and geography

Use `search_google_trends` for one job phrase, worldwide web search over the past 12 months unless specified. Check coverage and inspect top and rising related queries. Discard irrelevant or suspicious terms with a reason. Follow a useful related query with its own single-term request to locate regions. Keep period, geography, property and URL. Filter absent data and incomplete time buckets. A regional index is relative interest within a region. A rising related query's percentage belongs to its parent search and comparison period. Neither gives monthly search counts, customer location or sales. Multi-term regional shares answer a different question. Check a prospective market locally before recommending localization.

## What users need

- Use `search_reddit` with a job phrase and a comparison phrase such as "<competitor> alternative". Keep a fixed sort and limit, normally 25. Check title relevance, deduplicate IDs and cross-posts. Open high-value threads via `get_reddit_post`. Distinguish the question, answers, maker pitches and credible counterexamples. Record visible comments and partial status. Verify candidate communities with `get_reddit_subreddit_posts`. Distinguish brand-named forums from adjacent communities and confirmed official channels. Capture available rules before proposing participation. A failed read leaves existence unresolved. Without post timestamps report only new observations.
- Use `search_hackernews` for the job, products and alternatives separately. Open actual discussion using `get_hackernews_comments` on selected story IDs. Separate maker claims, users and historical context. Cite comment URLs. A complaint about a fork is evidence about that fork.
- Compare costs at the level of a completed task, including discovery, details, missing rows and retries. Record cheaper approaches people already use. Never claim savings without equivalent inputs and results.

## Products and ads

Inspect known Product Hunt listings with `get_producthunt_product` or discover adjacent products with `get_producthunt_topic`. Follow relevant launches and comments when available. Verify the destination domain. For each competitor capture promise, positive evidence, friction, alternative and one uncertain point. Distinguish launch copy from user evidence.

Use `search_meta_ads` for exact category phrases as well as brand names. Default to ten active ads worldwide per query without enrichment. Inspect page name, destination, ID and dates. Requery matching page IDs to verify. Deduplicate by Library ID. Distinguish a matching page from independently verified corporate ownership. Cite the ad URL, message and CTA. No match in a sample leaves the brand's ad activity unknown. Never infer spend, profitability or audience demand. For deeper creative review use the sibling competitor-ad-research skill if present.

## Instagram

For fresh scans use the installed instagram-outlier-finder skill or its sibling folder, respecting its watchlist, Sheet and scoring instructions. For saved runs reuse the timestamped listing and detail results without editing the Sheet. Use known handles only. If the scorer is unavailable, compare likes plus comments to the median of at least six other same-creator Reels with both metrics, median ≥5, candidate ≥25 and lift ≥2×. Label that fallback sample-wide. Retain rounding, separate details and creator attribution. Missing views stay unknown. Check dates before calling anything recent. Distinguish caption observations from watched footage. Two distinct creators using a format can justify trying it. They cannot establish why it worked.

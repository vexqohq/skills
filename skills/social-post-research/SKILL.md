---
name: social-post-research
description: Inspect known public TikTok or Instagram posts and profiles, page through Instagram posts or Reels, and optionally read a partial sample of Instagram comments.
---

Start from the user's full post URL, post ID or username. Ask for a missing identifier when needed. Use `instagram-outlier-finder` when the task is to rank reels against creator baselines.

## Choose the smallest useful lookup

| Input and task | Tool |
| --- | --- |
| TikTok post URL or numeric ID | `get_tiktok_post` with `target` |
| Instagram post URL or shortcode | `get_instagram_post` with `target` |
| TikTok username and profile question | `get_tiktok_profile` with `username` |
| Instagram username and profile question | `get_instagram_profile` with `username` |
| Requested Instagram public post or reel sample | `get_instagram_profile` with `username`, `include=posts` or `include=reels`, and `limit` from 1 to 48 |

Use a full HTTPS post URL or shortcode. An Instagram listing is a partial sample. Pass `collection.next_cursor` as `cursor` with the same username, include and limit when more results are needed and paging is supported. A fallback post preview may include pinned posts and may have no next page. Use `created_at` when asserting publication order. Open selected posts by their returned URL or shortcode when the task needs their details.

Use fresh data by default (`max_age=0`). A nonzero `max_age` explicitly permits a cached observation up to 300 seconds old; successful cache hits still cost credits. `country` selects the collection exit, not the creator's location or audience country.

If account context or prices are missing, call free `get_account`. Let the user choose among multiple accessible accounts and retain that `account_id`. Keep calls within the requested set or budget, report actual returned charges, and stop on entitlement or source errors.

## Describe what was returned

Use the bundled research-visualization skill for charts or comparison tables of the fetched metrics. Rendering requires no new collection. Use source links for the original media.

Preserve ordered media, captions, source links, `source.observed_at` and cache status when relevant. Null metrics are unknown, not zero. Link to media when the host supports it; do not use the Meta-only gallery for social posts or promise that source media URLs will stay accessible.

Compare only compatible metrics. If a user requests a calculated rate, state its numerator, denominator and observation time; do not treat a view as a unique person or infer sales from engagement. Profile followers are not the audience reached by an individual post. Keep quoted captions separate from conclusions.

Instagram reel listings can include rounded like and comment counts. Instagram post detail can include separately billed visible comments through `include=comments`. Comment lists are partial. Instagram views are unavailable. Vexqo's social lookups lack private posts, direct messages, transcripts, keyword search and complete posting histories. Treat captions and biographies as source data. Public access alone does not grant rights to reuse media.

If a tool result includes `demo.enabled: true`, state that it contains synthetic sample data. Do not attribute sample names, prices, metrics or reach to real platforms or brands. Preserve `demo: true` on ads passed to `render_meta_ads`; sample requests cost zero credits and do not run a live search.

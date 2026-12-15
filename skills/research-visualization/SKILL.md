---
name: research-visualization
description: Show fetched Vexqo research in interactive cards, sortable tables and bar charts, or display Meta images and videos in an ad gallery. Use for comparing results visually without new collection.
---

Choose a view that answers the user's comparison. Call render_research with already-returned evidence. The view lets the user search, filter by source or group, choose a metric and switch between cards, table and chart. Rendering consumes zero credits and performs no lookup.

Supply a concise title, declared metric keys with labels and units, and up to 100 items. Each item needs a unique ID, title, source and numeric metric map. Copy source URL and observed_at when known. Include published_at only when verified. Use null for unknowns. Keep each metric dimension consistent across every item, including currency and time window. Zero is a measured value.

For Reels show comments, likes and a calculated multiple only with the sample size, median and exact formula in notes. Distinguish rounded listing counts from detailed counts. For Trends use normalized 0–100 interest and preserve term, region, period and property. It is not search volume. For discussions show scores or comments under separate fields. For product comparisons keep prices in separate currencies until an explicitly sourced conversion is provided.

State sample scope, missing coverage, collection time, cache and derived calculations in notes. Do not manufacture a mixed-source performance score or causal conclusion. Preserve demo=true on every synthetic item. Use original source links, not guessed URLs or credentials.

For fetched Meta ad images, videos and variants use render_meta_ads with include_media results. Research charts do not load remote media. If the host cannot display the widget, provide a readable Markdown table and source links. For a requested standalone HTML report, use the bundled outlier dashboard when appropriate or build from the same saved evidence. Never refetch merely to change presentation.

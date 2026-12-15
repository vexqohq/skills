# Incremental refresh

The helper is offline. Use a stable, project-specific directory outside the skill, with a `runs/` folder for completed scans. Read the live watchlist first. For a Sheet, pass the current handles explicitly so a stale local copy cannot override edits. If the expected history is missing, check the workspace and saved Sheet observations before spending credits. Never mix live and demo results.

## Before collecting

```bash
python3 scripts/refresh.py "$workspace" plan creator.one creator.two
```

With no handles, plan reads `watchlist.json` (an object with a `creators` array). Pass only the handles requested for a one-off scan. Each output entry contains the arguments for one profile lookup. Profiles with at least seven distinct saved Reels with numeric likes and comments get a 12-item page. The rest get 24. A failed refresh leaves prior observations intact. The skill still needs a fresh listing to discover posts and updated counts. The first page may miss older Reels and updates beyond it.

Keep an in-progress JSON file outside `runs/`. Use the [snapshot format](dashboard.md) even for a Sheets-only scan. Set `min_multiple` from the project settings or use 2 by default. Preserve all page timestamps in UTC. Use a single run ID throughout the scan. As each call returns, save the response and charge in the draft. When resuming the same scan, skip profile attempts already recorded and honor any retry time.

## Before paying for Reel details

```bash
python3 scripts/refresh.py "$workspace" review "$draft" > "$workspace/review.json"
```

- Review uses the scorer on fresh listings. It fills the sample to at most 24 distinct Reels per creator with the latest prior observations from the last 90 days. Report the mixed observation times. Historical rows only supply baseline data. Count only current listings in coverage. No extra rows are added to an already full page.
- Exact, case-sensitive shortcodes match across all runs and creators, including collaborations. `new` means first observed, regardless of publication date. `known` Reels can still qualify on fresh metrics. Use saved publication dates and captions where available. Leave missing facts unknown. A stored detail count is historical. Display current listing counts and precision whenever fresh details are absent.
- Pick up to `remaining_detail_budget` unique URLs from `detail_candidates` across both ranking modes. This is a pool, not a request list. Record each attempted shortcode in `detail_attempts`, including failures. Store successful new details in `details` with the exact returned shortcode, source, caption, date, metrics and credits. Record an explicit paid refresh separately if requested. Never replay a known detail because a field is missing.
- Exclude `missing_shortcode` and `already_featured` from the shortlist. A repeat must still qualify as an outlier and gain at least 50% and 25 interactions over the higher of its previous listing and its last shortlisted listing. The `resurgent` flag signals growth in cumulative counts. It cannot establish a higher daily growth rate. Report both counts and any rounding. A repeat uses saved details at no new cost.
- Run review again after detail requests. Where Python is unavailable, apply the same rules using the saved run history and hidden Sheet rows (including shortlist format and exact shortcode). If history is unavailable, disclose the gap and skip uncertain detail requests.

## Save once

```bash
python3 scripts/refresh.py "$workspace" save "$draft"
```

Finalize `shortlist` with exact creator and shortcode pairs. Save checks eligibility and duplicates and writes a timestamped snapshot without rendering HTML. It preserves enrichment provenance and stores baseline-only observations separately in `baseline_pages`. Use the returned snapshot for exports. Never count baseline-only rows in the Sheet or run credits. If a Sheet export fails, resume it from the saved snapshot. For explicitly requested HTML, render after saving.

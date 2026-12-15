# Update the HTML dashboard

Use the configured workspace from the local watchlist reference. For other users, use their requested destination or a named project directory. Keep the workspace outside the public skill bundle. `watchlist.json` is the canonical configuration. `runs/` stores an immutable JSON snapshot per scan. `index.html` is a self-contained render, with an editable watchlist draft and a run selector.

```bash
python3 scripts/dashboard.py /path/to/workspace add-creator example example.two
python3 scripts/dashboard.py /path/to/workspace set-watchlist /path/to/watchlist.json
python3 scripts/dashboard.py /path/to/workspace save-run /path/to/completed-run.json
python3 scripts/dashboard.py /path/to/workspace render
```

- Start a refresh from `watchlist.json` and collect through Vexqo MCP as described in the skill. Apply an explicit requested addition or replacement to the canonical list first. A supplied one-off sample can be scanned without editing the saved list. The HTML editor saves a browser-local draft and can download its JSON or copy a Codex prompt that asks to save the edited list and refresh through the connected account.
- Save the complete run once. Use an ISO UTC `observed_at` and `id` derived from the first source observation. The input record contains `pages` (normalized successful profile responses accepted by `rank_reels.py`), `profiles` (all attempts with `creator`, `status`, `credits`, and optional `followers`), `details` (shortlisted observations with `shortcode`, `created_at`, `metrics`, `source`, `credits`), `shortlist` (ordered items with `creator`, `shortcode`, `observation` and optional `comparison`), `ideas` (ordered items with `title`, `fit`, `hook`, `demo`, `cta`, `measure` and optional `url`) and optional `pricing` (`usd`, `credits`, `url`). Include failures and unknown values in coverage. If a paid result's credits are unknown, use `null` for that line. Use 0 for an explicitly free read or a failed request that the tool reports as free. Preserve source observation time, cache flags and live versus fixture status in the pages and details. For demo runs include `demo: true` and avoid combining with live data in a run.
- Re-render from saved JSON for presentation-only changes. `save-run` updates the generated page automatically and preserves earlier runs. For positive USD estimates, save the reference pack used at the time of collection. Read back the title, run count and a representative shortlist entry. Link the finished HTML and report Vexqo usage for the current interaction.

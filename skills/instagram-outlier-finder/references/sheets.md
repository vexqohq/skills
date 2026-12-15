# Update the Google Sheet

Use the connected Google Sheets workflow. When a watchlist has a configured Sheet, reuse its URL and check the Drive account against the local watchlist reference. For exports of completed scans, use their saved inputs and results.

Keep the working view simple.

| Visible tab | Contents |
| --- | --- |
| Outliers | Latest scan date, Reel and creator coverage, run credits and estimated USD. Show up to five linked Reels with publication date, likes, comments, multiple and one-line format observation. End the visible report with the shortlist. |
| Watchlist | One editable column of public Instagram handles or profile URLs. For the compact Vexqo workbook, the current list starts at `B8`. Read the full used portion of that column before a watchlist run. Normalize and deduplicate, skipping blanks. Apply requested additions or removals in the sheet while keeping other rows as entered. |

The compact workbook uses `Outliers!B5:B6` for the latest date and totals and `B9:G13` for the shortlist. Update those cells in place for a fresh scan. Link the creator cells to the actual reels. Preserve the format and clear stale shortlist rows when a new run has fewer results. Keep measurement context and content ideas in the response when relevant. Read the live watchlist each time. A one-off list does not change it unless the user asks to save that list.

Keep supporting observations in hidden tabs. `Reel data` stores the observed likes and comments with precision, dates, source links, baseline and multiple. `Creator scans` logs attempted creators, unavailable listings, returned counts and listing credits. `Run log` stores the report date, run usage, pack price and ideas. On a refresh, match the current schema and add rows by run ID, using an observation timestamp for that ID. Match Reel rows by run ID, creator and shortcode, creator rows by run ID and creator, and usage rows by run ID. Check for existing rows before appending. Keep previous runs and user edits.

Verify the saved workbook by reading the visible tabs, the watchlist and a representative outlier row. Return the workbook link. If the connector cannot access the configured workbook, check its active Drive account and use an authorized Sheets session when available.

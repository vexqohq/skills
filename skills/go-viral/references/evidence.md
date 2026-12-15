# Replay a run without spending credits

Save one JSON object per line in `calls.jsonl`, in collection order within each query. Use unique local call IDs, public tool arguments, the response's structured content under `data`, and the collection time or date if the source lacks it. Keep returned request IDs where available. Remove credentials, account IDs, remaining balances and expiring media signatures. Record tool errors with `error` and omit `charged` unless the fee is confirmed. External reads count as zero Vexqo credits. Never mix older calls into a new ledger.

Example shape for a saved external observation

```json
{"id":"W1","tool":"public_web","args":{"url":"https://example.org/"},"observed_at":"2026-01-01","data":{"note":"Illustrative shape only"},"charged":0}
```

From the skill folder run

```sh
python3 scripts/evidence.py "$RUN/calls.jsonl"
python3 scripts/evidence.py "$NEXT/calls.jsonl" --previous "$RUN/calls.jsonl"
```

Supply one `--previous` per earlier ledger, oldest first. Rebuild the two derived files whenever the ledger changes. If Python is unavailable, perform the same accounting in the available analysis tool.

- `sources.csv` maps each call to inputs, time, response status, charges and source. Cite individual items using their own links. The CSV and raw captures stay private.
- `summary.json` totals the current file only. Unknown charges remain unresolved. It matches Reddit lists only for identical tool and arguments. First observation has null comparison. A later empty list means no unseen IDs in the returned sample. Preserve any timeout and missing-ID warnings. An unfamiliar ID may belong to an old post. A missing ID does not imply deletion. Changes to existing conversations require a separate check.
- Keep results and hypotheses separate in `report.md`. Cite the archive path and original call/time for any saved watchlist rows. Drafts should be portable without raw captures. Never send or publish a ledger, account details, handles list or personal workspace paths in a demo.

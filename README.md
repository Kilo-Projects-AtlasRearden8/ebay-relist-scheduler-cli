# eBay Relist Scheduler CLI

A local-first Python CLI that helps eBay resellers track which listings have
expired and when each one is due to be relisted. It stores everything in a
local JSON file, computes the next relist date automatically, and exports a CSV
of due relists. No API keys, no accounts, no network calls.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io).

## Usage

Run from the folder where you want your `relists.json` storage file to live.

Add a listing to track:

```bash
python relist.py add --title "Vintage Levi's Denim Jacket" \
  --item-id LVJ123 --expires 2026-12-05 --notes "Size M, good condition"
```

List all tracked listings:

```bash
python relist.py list
```

Show listings due for relist today:

```bash
python relist.py due
```

Mark a listing as relisted (bumps attempts, sets a new 30-day expiry):

```bash
python relist.py relist --item-id LVJ123
```

Export all listings to CSV:

```bash
python relist.py export --out relists.csv
```

Stop tracking a listing:

```bash
python relist.py remove --item-id LVJ123
```

Use a different storage file:

```bash
python relist.py --data /path/to/relists.json list
```

## Commands

| Command | Purpose |
|---------|---------|
| `add` | Track a new listing (title, item ID, expiry date) |
| `list` | Show every tracked listing with its next relist date |
| `due` | Show only listings due (or overdue) for relist today |
| `relist` | Mark a listing relisted, increment attempts, recompute dates |
| `remove` | Stop tracking a listing |
| `export` | Write all listings to a CSV file |

## How it works

Each listing is stored in `relists.json` with its expiry date, relist attempts,
and a `next_relist_date` computed as `expires + relist-after-days` (default 7
days). When you relist an item, the attempt counter increases, a new 30-day
expiry is set from today, and the next relist date is recomputed. Everything
stays on your machine; nothing is sent anywhere.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

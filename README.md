# eBay Relist Scheduler CLI

A friendly, local-first command-line tool that helps eBay resellers keep track of which listings have expired and when each one is due to be relisted. Everything stays on your computer — no API keys, no accounts, no network calls.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io).

## Who this is for

If you sell on eBay and track your listings from memory, a notebook, or a phone calendar, this tool is for you. It's especially helpful if you juggle dozens of active listings and need to know at a glance:

- Which listings have expired and need to be relisted
- When each listing is due to be relisted
- How many times you've already relisted each item

No eBay seller experience required — if you can run a command in a terminal, you can use this.

## Usage

Run from the folder where you want your `relists.json` storage file to live.

### Add a listing to track

```bash
python3 relist.py add --title "Vintage Levi's Denim Jacket" \
  --item-id LVJ123 --expires 2026-12-05 --notes "Size M, good condition"
```

### List all tracked listings

```bash
python3 relist.py list
```

### Show listings due for relist today

```bash
python3 relist.py due
```

### Mark a listing as relisted

```bash
python3 relist.py relist --item-id LVJ123
```

This bumps the relist attempt counter, sets a new 30-day expiry from today, and recomputes the next relist date.

### Stop tracking a listing

```bash
python3 relist.py remove --item-id LVJ123
```

### Export all listings to CSV

```bash
python3 relist.py export --out relists.csv
```

### Use a different storage file

```bash
python3 relist.py --data /path/to/relists.json list
```

## Commands

| Command | What it does |
|---------|-------------|
| `add` | Track a new listing (title, item ID, expiry date, optional notes) |
| `list` | Show every tracked listing with its next relist date |
| `due` | Show only listings due or overdue for relist today |
| `relist` | Mark a listing relisted (increments attempts, recomputes dates) |
| `remove` | Stop tracking a listing |
| `export` | Write all listings to a CSV file |

## How it works

Each listing is stored in a local `relists.json` file with its title, item ID, expiry date, relist attempts, and next relist date. The next relist date is computed automatically as the expiry date plus your chosen interval (default: 7 days after expiry).

When you relist an item, the attempt counter goes up by one, a new 30-day expiry is set from today, and the next relist date is recomputed. Everything stays on your machine — nothing is sent anywhere, and no API keys are needed.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

All tests cover the date logic (computing next relist dates, checking if a listing is due, and calculating days until due).

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

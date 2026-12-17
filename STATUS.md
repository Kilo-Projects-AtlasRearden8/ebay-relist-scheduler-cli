# Build Status

## What was built

A local-first Python CLI (`relist.py`) for eBay resellers to track expired listings and their relist schedule. Features:

- **Add listings** with title, item ID, expiry date, notes, and configurable relist interval
- **List all tracked listings** showing next relist date and days-until-due / overdue status
- **Show due listings** — only items due/overdue for relist today
- **Mark relisted** — increments attempt counter, sets new 30-day expiry, recomputes next relist date
- **Remove listings** from tracking
- **Export to CSV** with overdue flag and days-until-due columns
- **Local JSON storage** (`relists.json`) — no API keys, no network calls, no accounts

Tests in `tests/test_dates.py` cover:
- `compute_next_relist_date` with default and custom intervals
- `is_due` on due date, overdue, and before due date
- `days_until` positive, zero, and negative (overdue)
- `status_text` for due today, overdue, and future dates
- `new_listing` with defaults and custom intervals

## How to run

```bash
# From the project folder
python3 relist.py --help              # show commands
python3 relist.py add --title "Item" --item-id ABC123 --expires 2026-12-05
python3 relist.py list
python3 relist.py due
python3 relist.py relist --item-id ABC123
python3 relist.py export --out relists.csv
python3 relist.py remove --item-id ABC123

# Run tests
python3 -m unittest discover -s tests -v
```

## Verification results

- **All 13 unit tests pass** (date logic, status text, new_listing)
- **CLI help** displays correctly
- **Add, list, due, relist, remove, export** all work end-to-end
- **CSV export** produces valid CSV with all expected columns
- **JSON storage** persists correctly across commands
- **Bad date input** shows a clean error message instead of a crash
- **README.md** has Usage section with copy-paste commands using `python3`
- **LICENSE** contains exact copyright line: `Copyright (c) 2026 Asdale Dynamics, LLC`
- **README** credits Asdale Dynamics, LLC

## Known gaps

- No automatic reminders/notifications (purely pull-based)
- No eBay API integration — user must manually track item IDs and expiry dates
- Single JSON file per folder (no multi-user or concurrent access protection)
- Listing statuses are simple strings; no state machine enforcement
- No command to edit an existing listing's fields (must remove and re-add)
- No bulk import from CSV

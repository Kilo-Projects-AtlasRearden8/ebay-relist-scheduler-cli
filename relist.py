"""ebay-relist-scheduler: local-first CLI for tracking eBay listing relists.

Stores listings in a local JSON file and computes the next relist date for
each one. No API keys, no accounts, no network calls.
"""

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime, timedelta

DEFAULT_DATA_FILE = "relists.json"
DEFAULT_RELIST_AFTER_DAYS = 7
DEFAULT_LISTING_DAYS = 30


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def format_date(d):
    return d.isoformat()


def compute_next_relist_date(expires, relist_after_days):
    """Return the date a listing is due to be relisted after it expires."""
    return expires + timedelta(days=relist_after_days)


def status_text(next_relist_date, today=None):
    """Return a human-readable relist status string for a listing."""
    if today is None:
        today = date.today()
    delta = (next_relist_date - today).days
    if delta == 0:
        return "due today"
    if delta < 0:
        return f"{-delta} days overdue"
    return f"{delta} days"


def is_due(next_relist_date, today=None):
    """True when a listing is due (or overdue) for relist on `today`."""
    if today is None:
        today = date.today()
    return next_relist_date <= today


def days_until(next_relist_date, today=None):
    """Days remaining until a listing is due to relist (negative if overdue)."""
    if today is None:
        today = date.today()
    return (next_relist_date - today).days


def load_entries(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    return list(data.get("listings", []))


def save_entries(path, entries):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"listings": entries}, handle, indent=2)


def find_entry(entries, item_id):
    for index, entry in enumerate(entries):
        if entry.get("item_id") == item_id:
            return index, entry
    return None, None


def new_listing(title, item_id, expires, notes="",
                relist_after_days=DEFAULT_RELIST_AFTER_DAYS,
                listing_days=DEFAULT_LISTING_DAYS):
    exp = parse_date(expires)
    return {
        "title": title,
        "item_id": item_id,
        "expires": format_date(exp),
        "relist_after_days": relist_after_days,
        "next_relist_date": format_date(compute_next_relist_date(exp, relist_after_days)),
        "listing_days": listing_days,
        "relist_attempts": 0,
        "status": "active",
        "notes": notes,
    }


def cmd_add(args):
    entries = load_entries(args.data)
    _, existing = find_entry(entries, args.item_id)
    if existing is not None:
        print(f"error: listing {args.item_id} already exists", file=sys.stderr)
        return 1
    try:
        entry = new_listing(args.title, args.item_id, args.expires, args.notes,
                            args.relist_after_days, args.listing_days)
    except ValueError:
        print(f"error: invalid expiry date '{args.expires}' (use YYYY-MM-DD)", file=sys.stderr)
        return 1
    entries.append(entry)
    save_entries(args.data, entries)
    print(f"added {args.item_id}: due {entry['next_relist_date']}")
    return 0


def cmd_list(args):
    entries = load_entries(args.data)
    today = date.today()
    if not entries:
        print("no listings tracked")
        return 0
    print(f"{'ITEM ID':<14} {'TITLE':<38} {'EXPIRES':<11} {'DUE RELIST':<12} {'ATTEMPTS':<9} STATUS")
    for entry in entries:
        due = parse_date(entry["next_relist_date"])
        print(f"{entry['item_id']:<14} {entry['title'][:38]:<38} "
              f"{entry['expires']:<11} {entry['next_relist_date']:<12} "
              f"{entry['relist_attempts']:<9} {entry['status']} ({status_text(due, today)})")
    return 0


def cmd_due(args):
    entries = load_entries(args.data)
    today = date.today()
    due_list = [e for e in entries if is_due(parse_date(e["next_relist_date"]), today)]
    if not due_list:
        print("no listings due for relist")
        return 0
    print(f"{'ITEM ID':<14} {'TITLE':<38} {'EXPIRED':<11} {'DUE RELIST':<12} {'OVERDUE BY':<11}")
    for entry in due_list:
        due = parse_date(entry["next_relist_date"])
        print(f"{entry['item_id']:<14} {entry['title'][:38]:<38} "
              f"{entry['expires']:<11} {entry['next_relist_date']:<12} "
              f"{-days_until(due, today)} days")
    return 0


def cmd_relist(args):
    entries = load_entries(args.data)
    index, entry = find_entry(entries, args.item_id)
    if entry is None:
        print(f"error: listing {args.item_id} not found", file=sys.stderr)
        return 1
    entry["relist_attempts"] += 1
    new_expires = date.today() + timedelta(days=args.listing_days)
    entry["expires"] = format_date(new_expires)
    entry["next_relist_date"] = format_date(compute_next_relist_date(new_expires, entry["relist_after_days"]))
    entry["status"] = "relisted"
    entries[index] = entry
    save_entries(args.data, entries)
    print(f"relisted {args.item_id} (attempt {entry['relist_attempts']}): "
          f"expires {entry['expires']}, due {entry['next_relist_date']}")
    return 0


def cmd_remove(args):
    entries = load_entries(args.data)
    index, entry = find_entry(entries, args.item_id)
    if entry is None:
        print(f"error: listing {args.item_id} not found", file=sys.stderr)
        return 1
    entries.pop(index)
    save_entries(args.data, entries)
    print(f"removed {args.item_id}")
    return 0


def cmd_export(args):
    entries = load_entries(args.data)
    today = date.today()
    fieldnames = ["item_id", "title", "expires", "next_relist_date",
                  "relist_after_days", "listing_days", "relist_attempts",
                  "status", "notes", "overdue", "days_until_due"]
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for entry in entries:
            due = parse_date(entry["next_relist_date"])
            writer.writerow({
                "item_id": entry["item_id"],
                "title": entry["title"],
                "expires": entry["expires"],
                "next_relist_date": entry["next_relist_date"],
                "relist_after_days": entry["relist_after_days"],
                "listing_days": entry["listing_days"],
                "relist_attempts": entry["relist_attempts"],
                "status": entry["status"],
                "notes": entry["notes"],
                "overdue": "yes" if is_due(due, today) else "no",
                "days_until_due": days_until(due, today),
            })
    print(f"exported {len(entries)} listings to {args.out}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        description="Track eBay listing relist dates locally (JSON storage).")
    parser.add_argument("--data", default=DEFAULT_DATA_FILE,
                        help="path to the local JSON storage file")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="add a listing to track")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--item-id", required=True)
    p_add.add_argument("--expires", required=True, help="YYYY-MM-DD listing expiry date")
    p_add.add_argument("--notes", default="")
    p_add.add_argument("--relist-after-days", type=int, default=DEFAULT_RELIST_AFTER_DAYS)
    p_add.add_argument("--listing-days", type=int, default=DEFAULT_LISTING_DAYS)
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="list all tracked listings")
    p_list.set_defaults(func=cmd_list)

    p_due = sub.add_parser("due", help="show listings due for relist today")
    p_due.set_defaults(func=cmd_due)

    p_relist = sub.add_parser("relist", help="mark a listing as relisted")
    p_relist.add_argument("--item-id", required=True)
    p_relist.add_argument("--listing-days", type=int, default=DEFAULT_LISTING_DAYS)
    p_relist.set_defaults(func=cmd_relist)

    p_remove = sub.add_parser("remove", help="stop tracking a listing")
    p_remove.add_argument("--item-id", required=True)
    p_remove.set_defaults(func=cmd_remove)

    p_export = sub.add_parser("export", help="export listings to CSV")
    p_export.add_argument("--out", required=True)
    p_export.set_defaults(func=cmd_export)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())


#!/usr/bin/env python3
"""Build/update the Calvin & Hobbes date -> original GoComics image URL index.

Run from the repository root:
  python update_comics.py
  python update_comics.py --start-date 1990-01-01 --end-date 1990-12-31
  python update_comics.py --only-missing
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import date, timedelta
from pathlib import Path

START_DEFAULT = date(1985, 11, 18)
END_DEFAULT = date(1995, 12, 31)

OUTPUT = Path("comics.json")

URL_RE = re.compile(
    r"^https://assets\.amuniversal\.com/[a-f0-9]+"
    r"(?:\.[a-z0-9]+)?(?:\?.*)?$",
    re.I,
)


def parse_date(value: str) -> date:
    return date.fromisoformat(value)


def load_index() -> dict[str, str]:
    if not OUTPUT.exists():
        return {}

    try:
        data = json.loads(OUTPUT.read_text(encoding="utf-8"))

        if isinstance(data, dict):
            return {
                str(k): str(v)
                for k, v in data.items()
                if isinstance(k, str) and isinstance(v, str)
            }

    except (OSError, json.JSONDecodeError):
        pass

    return {}


def save_index(index: dict[str, str]) -> None:
    temp = OUTPUT.with_suffix(".json.tmp")

    temp.write_text(
        json.dumps(index, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    temp.replace(OUTPUT)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Index original GoComics image URLs for Calvin & Hobbes."
    )

    parser.add_argument(
        "--start-date",
        default=START_DEFAULT.isoformat(),
    )

    parser.add_argument(
        "--end-date",
        default=END_DEFAULT.isoformat(),
    )

    parser.add_argument(
        "--only-missing",
        action="store_true",
        help="Keep existing entries and retry dates without an entry.",
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=0.6,
        help="Pause between GoComics requests (default: 0.6 seconds).",
    )

    args = parser.parse_args()

    start = parse_date(args.start_date)
    end = parse_date(args.end_date)

    if end < start:
        parser.error("--end-date must be on or after --start-date")

    try:
        import comics

    except ImportError:
        print(
            "Missing dependency. Install it with: "
            "python -m pip install --upgrade comics",
            file=sys.stderr,
        )
        return 2

    index = load_index()

    total = (end - start).days + 1

    added = 0
    skipped = 0
    missing = 0

    print(
        f"Indexing Calvin & Hobbes from {start} through {end} "
        f"({total} calendar dates).",
        flush=True,
    )

    for number in range(total):
        day = start + timedelta(days=number)
        key = day.isoformat()

        if args.only_missing and key in index:
            skipped += 1
            continue

        try:
            # Explicitly request Playwright rather than relying on
            # the library's automatic browser/request selection.
            strip = comics.search(
                "calvinandhobbes",
                date=key,
                force_playwright=True,
            )

            image_url = getattr(strip, "image_url", None)

            if image_url and URL_RE.match(image_url):
                index[key] = image_url
                added += 1

                print(
                    f"[{number + 1}/{total}] {key}: found",
                    flush=True,
                )

            else:
                missing += 1

                print(
                    f"[{number + 1}/{total}] {key}: "
                    "no usable image URL",
                    flush=True,
                )

        except Exception as exc:
            name = type(exc).__name__

            if name in {
                "ComicsBlockedError",
                "ComicsPlaywrightError",
            }:
                print(
                    f"GoComics request failed on {key} ({name}). "
                    "Saving progress and stopping.",
                    file=sys.stderr,
                    flush=True,
                )

                save_index(index)
                break

            missing += 1

            print(
                f"[{number + 1}/{total}] {key}: "
                f"unavailable ({name})",
                flush=True,
            )

        if (number + 1) % 25 == 0:
            save_index(index)

        if args.delay > 0 and number + 1 < total:
            time.sleep(args.delay)

    save_index(index)

    print()
    print("Finished.")
    print(f"Total indexed URLs: {len(index)}")
    print(f"Added/updated: {added}")
    print(f"Already present: {skipped}")
    print(f"Unavailable in this run: {missing}")

    print(
        "If the run stopped due to a temporary GoComics issue, "
        "wait before trying again with --only-missing."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

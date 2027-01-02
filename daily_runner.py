"""Backfill-safe generator for Daily Growth.

The calendar date is determined in Asia/Kathmandu. Each date receives 2–4
project folders. Repeated runs are idempotent and fill partially completed days.
"""
from __future__ import annotations

import argparse
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from daily import PROJECTS

TIME_ZONE = ZoneInfo("Asia/Kathmandu")
DEFAULT_LOOKBACK_DAYS = 90


def tracked_start_date(daily_root: Path, fallback: date) -> date:
    """Find the first dated item already present under daily/."""
    if not daily_root.exists():
        return fallback

    dates: list[date] = []
    for item in daily_root.iterdir():
        name = item.name.removesuffix(".md")
        try:
            dates.append(date.fromisoformat(name))
        except ValueError:
            continue
    return min(dates, default=fallback)


def project_names_for_day(daily_root: Path, day: date) -> set[str]:
    folder = daily_root / day.isoformat()
    if not folder.is_dir():
        return set()
    return {
        child.name
        for child in folder.iterdir()
        if child.is_dir() and child.name in PROJECTS
    }


def _write_project(daily_root: Path, day: date, name: str) -> None:
    if name not in PROJECTS:
        raise ValueError(f"Unknown project: {name}")

    folder = daily_root / day.isoformat() / name
    folder.mkdir(parents=True, exist_ok=True)
    source_path = folder / "main.py"
    readme_path = folder / "README.md"

    # Never overwrite a non-empty tracked project. Complete missing files
    # after an interrupted earlier run.
    if not source_path.exists() or source_path.stat().st_size == 0:
        source_path.write_text(PROJECTS[name]["source"], encoding="utf-8")

    features = "\n".join(f"- {feature}" for feature in PROJECTS[name]["features"])
    readme = (
        f"# {name.replace('_', ' ').title()}\n\n"
        f"{PROJECTS[name]['description']}\n\n"
        f"## Features\n\n{features}\n\n"
        "## Requirements\n\n"
        "Python 3.10+; standard library only.\n\n"
        "## Usage\n\n"
        "Run python main.py --help to see available commands.\n"
    )
    if not readme_path.exists() or readme_path.stat().st_size == 0:
        readme_path.write_text(readme, encoding="utf-8")


def create_backlog(
    root: Path,
    today: date,
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
    manifest_path: Path | None = None,
) -> list[tuple[str, str]]:
    """Create missing projects for every date in the bounded recovery window."""
    if lookback_days < 1:
        raise ValueError("lookback_days must be at least 1")

    daily_root = root / "daily"
    fallback_start = today - timedelta(days=lookback_days - 1)
    start = max(fallback_start, tracked_start_date(daily_root, fallback_start))
    generated: list[tuple[str, str]] = []

    if manifest_path is not None:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text("", encoding="utf-8")

    day = start
    while day <= today:
        existing = project_names_for_day(daily_root, day)

        # Repair a directory left incomplete by an interrupted earlier run.
        for name in sorted(existing):
            project_folder = daily_root / day.isoformat() / name
            source_file = project_folder / "main.py"
            readme_file = project_folder / "README.md"
            if (
                not source_file.is_file()
                or source_file.stat().st_size == 0
                or not readme_file.is_file()
                or readme_file.stat().st_size == 0
            ):
                _write_project(daily_root, day, name)
                generated.append((day.isoformat(), name))
                print(f"REPAIRED {day.isoformat()} {name}")

        target_count = random.Random(day.isoformat()).randint(2, 4)
        needed = max(0, target_count - len(existing))

        if needed:
            recent: set[str] = set()
            for offset in range(1, 4):
                recent.update(
                    project_names_for_day(daily_root, day - timedelta(days=offset))
                )

            candidates = sorted(set(PROJECTS) - recent - existing)
            if len(candidates) < needed:
                # This fallback only matters for unusually dense historical
                # folders; it still avoids duplicates within the current day.
                candidates = sorted(set(PROJECTS) - existing)
            if len(candidates) < needed:
                raise RuntimeError(
                    f"Not enough unique project templates to complete {day.isoformat()}"
                )

            rng = random.Random(day.isoformat())
            selected = rng.sample(candidates, needed)
            for name in selected:
                _write_project(daily_root, day, name)
                generated.append((day.isoformat(), name))
                print(f"GENERATED {day.isoformat()} {name}")

        actual = project_names_for_day(daily_root, day)
        if len(actual) < target_count:
            raise RuntimeError(
                f"{day.isoformat()} has {len(actual)} projects; expected {target_count}"
            )
        print(f"DAY_OK {day.isoformat()} projects={len(actual)} target={target_count}")
        day += timedelta(days=1)

    if manifest_path is not None and generated:
        with manifest_path.open("a", encoding="utf-8", newline="\n") as handle:
            for day_text, name in generated:
                handle.write(f"{day_text}\t{name}\n")

    print(
        f"BACKFILL_COMPLETE generated={len(generated)} "
        f"window_start={start.isoformat()} window_end={today.isoformat()}"
    )
    return generated


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate and recover Daily Growth entries without requiring a local machine."
    )
    parser.add_argument(
        "--lookback-days",
        type=int,
        default=DEFAULT_LOOKBACK_DAYS,
        help=f"Maximum recovery window (default: {DEFAULT_LOOKBACK_DAYS} days).",
    )
    parser.add_argument(
        "--today",
        type=date.fromisoformat,
        help="Override the Nepal calendar date for tests (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Repository root (default: current directory).",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Write generated date/project pairs as tab-separated rows.",
    )
    args = parser.parse_args()

    today = args.today or datetime.now(TIME_ZONE).date()
    create_backlog(args.root.resolve(), today, args.lookback_days, args.manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

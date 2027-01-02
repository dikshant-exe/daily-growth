# Daily Growth

**A growing collection of small, practical Python projects — built and checked through GitHub Actions.**

Daily Growth is designed to run without your laptop being online and without you opening GitHub every day. It builds small Python tools, validates them, and records them under their intended Nepal calendar date.

## What you'll find here

- **Practical Python tools** for everyday tasks, data handling, study, productivity, and file management.
- **Self-contained projects** with their own source code and README.
- **A dated history** under daily/YYYY-MM-DD/.
- **Automated template validation and recovery tests** before generated projects are committed.

## How the automation works

Two scheduled workflows call the same reusable generator:

- **Primary workflow:** scheduled hourly at minute 17 UTC (about minute 02 in Nepal).
- **Watchdog workflow:** scheduled hourly at minute 47 UTC (about minute 32 in Nepal).
- **Failure recovery:** the watchdog also retries after the primary workflow finishes unsuccessfully.
- **Shared lock:** both paths use the same concurrency group so they cannot generate the same backlog at the same time.

The generator reconciles the previous **90 days** on every run. It works through dates in order, completes partially generated days, and fills missing days with 2–4 projects per date. Repeated runs are idempotent: completed dates are left alone, and a later run catches up anything missed while GitHub Actions was unavailable.

Project folders keep the date they belong to. Git commit timestamps record when the recovery actually happened; the automation does not forge historical commit dates.

GitHub scheduled events are best-effort, so no GitHub-only design can promise that a job starts at an exact time or runs while GitHub Actions itself is unavailable. The staggered watchdog, automatic failed-run retry, and 90-day catch-up are designed to recover without requiring a daily check-in. Missing dates older than the 90-day recovery window are not automatically rebuilt.

## Repository layout

- .github/workflows/daily.yml — primary scheduled workflow and manual recovery entry point.
- .github/workflows/generate.yml — shared generator, validation, locking, and commit logic.
- .github/workflows/watchdog.yml — staggered schedule and failed-run retry.
- daily/YYYY-MM-DD/project-name/ — dated project source and README files.
- tests/test_daily_runner.py — recovery and idempotency tests.
- daily.py — project catalogue and one-project local generator.
- daily_runner.py — rolling daily reconciliation and catch-up engine.

## Run a project generator locally

Requirements: Python 3.12 or newer.

    git clone https://github.com/dikshant-exe/daily-growth.git
    cd daily-growth
    python daily.py --help
    python daily.py expense_tracker

The local generator writes into today's Asia/Kathmandu date folder. The scheduled recovery runner is used by GitHub Actions.

## Technologies

- Python
- Git and GitHub
- GitHub Actions
- Markdown

## Why this project exists

The goal isn't to inflate a contribution graph. It's to build a traceable collection of small programs, practise shipping working code, and make each project understandable enough for someone else to explore.

---

**Maintainer:** [Dikshant Shrestha](https://github.com/dikshant-exe) · **Repository:** [dikshant-exe/daily-growth](https://github.com/dikshant-exe/daily-growth)

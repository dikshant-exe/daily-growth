# Daily Growth

**A growing collection of small, practical Python projects — built and checked through GitHub Actions.**

Daily Growth is a hands-on software-development log focused on building useful tools, exploring automation, and improving through small, repeatable releases.

## What you'll find here

- **Practical Python tools** for everyday tasks, data handling, study, productivity, and file management.
- **Readable, self-contained projects** with their own source code and README.
- **A dated project history** under `daily/YYYY-MM-DD/`, so each addition has a clear place.
- **Automated validation** before a generated project is committed.

## How it works

The project catalogue and generator live in [`daily.py`](daily.py). GitHub Actions runs the workflow in [`.github/workflows/daily.yml`](.github/workflows/daily.yml).

The workflow is scheduled in the `Asia/Kathmandu` time zone. It selects a small number of project slots for the day, generates due projects, checks Python syntax, runs each project's `--help` command, verifies its README exists, and commits the result.

The schedule targets **2–4 project updates per day**, at selected 15-minute slots between **12:00 PM and 5:45 PM Nepal time**. GitHub may delay scheduled workflow starts, so the exact push time is not guaranteed. You can also start the workflow manually from the repository's Actions tab.

## Repository layout

```text
daily-growth/
├── .github/
│   └── workflows/
│       └── daily.yml
├── daily/
│   └── YYYY-MM-DD/
│       └── project-name/
│           ├── main.py
│           └── README.md
├── daily.py
└── README.md
```

## Run a project generator locally

Requirements: Python 3.12 or newer.

```bash
git clone https://github.com/dikshant-exe/daily-growth.git
cd daily-growth
python daily.py --help
```

Use the project name shown by the generator's help output to generate an individual project. Generated projects are written into the dated `daily/` directory.

## Technologies

- Python
- Git and GitHub
- GitHub Actions
- Markdown

## Why this project exists

The goal isn't to inflate a contribution graph. It's to build a traceable collection of small programs, practise shipping working code, and make each project understandable enough for someone else to explore.

---

**Maintainer:** [Dikshant Shrestha](https://github.com/dikshant-exe) · **Repository:** [dikshant-exe/daily-growth](https://github.com/dikshant-exe/daily-growth)

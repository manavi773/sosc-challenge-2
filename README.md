# First-PR Readiness Checker

A small command-line tool that checks whether a GitHub repository is "first-PR ready" before a beginner forks and clones it.

## The Problem
Beginners contributing to open-source projects on GitHub often waste time forking, cloning, and writing code before realizing a repository lacks basic onboarding guardrails—such as a `CONTRIBUTING.md`, pull request or issue templates, or clear local setup and test commands—or shows signs of inactive maintenance.

## What This Tool Does
Given a GitHub repository URL (or `owner/repo`) or a local folder path, the script checks key beginner-readiness signals and prints a quick **Ready / Warning / Missing** summary so you know what to expect before spending hours on a PR:

- **`README.md`** — Exists and mentions setup/run/test commands.
- **`CONTRIBUTING.md`** — Explains branching, commit, or PR guidelines.
- **PR Template** — Checks for `.github/PULL_REQUEST_TEMPLATE.md` (or lowercase equivalent).
- **Issue Templates** — Checks for `.github/ISSUE_TEMPLATE/`.
- **Activity Signal** — Flags archived or stale repositories (when checking via the GitHub API).

## How to Run It

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/manavi773/sosc-challenge-2.git](https://github.com/manavi773/sosc-challenge-2.git)
   cd sosc-challenge-2
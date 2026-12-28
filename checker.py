import json
import os
import sys


def _has_setup_run_test_commands(readme_text: str) -> bool:
    """Heuristic: look for common command keywords in README content."""
    if not readme_text:
        return False
    text = readme_text.lower()
    keywords = {"install", "run", "test", "make", "pytest", "npm", "cargo", "go test", "cargo test"}
    return any(kw in text for kw in keywords)


def check_local(repo_path: str) -> None:
    """Check a local repository folder for beginner-readiness signals."""
    if not os.path.isdir(repo_path):
        print(f"[ERROR] Path is not a directory: {repo_path}")
        sys.exit(1)

    print(f"Checking local: {os.path.abspath(repo_path)}\n")

    ok = 0
    warn = 0
    err = 0  # completely missing / error

    # --- README.md ---
    readme_path = os.path.join(repo_path, "README.md")
    readme_text = ""
    if os.path.isfile(readme_path):
        try:
            with open(readme_path, "r", encoding="utf-8") as f:
                readme_text = f.read()
        except Exception as e:
            print(f"[ERR] Could not read README.md: {e}")
            readme_text = ""
    if os.path.isfile(readme_path):
        print("[OK]      README.md found")
        if _has_setup_run_test_commands(readme_text):
            print("  [OK]     Mentions setup/run/test commands")
            ok += 1
        else:
            print("  [WARN]   Does not mention setup/run/test commands")
            warn += 1
    else:
        print("[WARN]    README.md not found")
        err += 1

    # --- CONTRIBUTING.md ---
    contributing_path = os.path.join(repo_path, "CONTRIBUTING.md")
    if os.path.isfile(contributing_path):
        print("[OK]      CONTRIBUTING.md found")
        ok += 1
    else:
        print("[WARN]    CONTRIBUTING.md not found")
        warn += 1

    # --- PR template ---
    template_dir = os.path.join(repo_path, ".github")
    template_path = os.path.join(template_dir, "PULL_REQUEST_TEMPLATE.md")
    if os.path.isfile(template_path):
        print("[OK]      PR template found (.github/PULL_REQUEST_TEMPLATE.md)")
        ok += 1
    else:
        # also check lowercase
        lc_template_path = os.path.join(template_dir, "pull_request_template.md")
        if os.path.isfile(lc_template_path):
            print("[OK]      PR template found (.github/pull_request_template.md) — lowercase")
            ok += 1
        else:
            print("[WARN]    PR template not found at .github/PULL_REQUEST_TEMPLATE.md")
            warn += 1

    # --- Issue templates ---
    issue_template_dir = os.path.join(repo_path, ".github", "ISSUE_TEMPLATE")
    issue_template_dir_lower = os.path.join(repo_path, ".github", "issue_template")
    if os.path.isdir(issue_template_dir):
        print("[OK]      Issue templates found (.github/ISSUE_TEMPLATE/)")
        ok += 1
    elif os.path.isdir(issue_template_dir_lower):
        print("[OK]      Issue templates found (.github/issue_template/) — lowercase")
        ok += 1
    else:
        # Also check if any .md file under .github/ has "issue" in name
        has_issue_template = False
        if os.path.isdir(template_dir):
            for fname in os.listdir(template_dir):
                if "issue" in fname.lower() and fname.endswith(".md"):
                    has_issue_template = True
                    break
        if has_issue_template:
            print("[OK]      Issue templates found (named with 'issue' under .github/)")
            ok += 1
        else:
            print("[WARN]    Issue templates not found at .github/ISSUE_TEMPLATE/")
            warn += 1

    # --- Verdict ---
    # Ready: no missing items, at most 1 warning
    # Warning: 2+ warnings
    # Missing: any completely missing item
    if err == 0 and warn <= 1:
        verdict = "Ready"
    elif warn >= 2:
        verdict = "Warning"
    else:
        verdict = "Missing"

    print(f"\n{'='*40}")
    print(f"Verdict: {verdict}")
    print(f"  + {ok} check(s) passed, - {warn} warning(s), x {err} error(s)")
    if err == 0 and warn == 0:
        print("  This repo looks beginner-friendly!")
    print(f"{'='*40}")


def check_repo(repo_slug: str) -> None:
    """Check a GitHub repo via the API (original behaviour + summary)."""
    import urllib.error
    import urllib.request

    repo_slug = repo_slug.strip().removeprefix("https://github.com/").strip("/")
    api_url = f"https://api.github.com/repos/{repo_slug}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "sosc-readiness-checker"})

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            meta = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"[ERROR] Could not fetch {repo_slug} (HTTP {e.code})")
        return
    except urllib.error.URLError as e:
        print(f"[ERROR] Network error while fetching {repo_slug}: {e}")
        return

    print(f"Checking: {repo_slug}")
    if meta.get("archived"):
        print("[WARN]    Repository is archived")

    ok = 0
    warn = 0
    err = 0

    candidates = [
        ("README.md", "README.md"),
        ("CONTRIBUTING.md", "CONTRIBUTING.md"),
        ("PR template", ".github/PULL_REQUEST_TEMPLATE.md"),
        ("Issue templates", ".github/ISSUE_TEMPLATE"),
    ]

    for label, path in candidates:
        content_url = f"https://api.github.com/repos/{repo_slug}/contents/{path}"
        creq = urllib.request.Request(content_url, headers={"User-Agent": "sosc-readiness-checker"})
        try:
            with urllib.request.urlopen(creq, timeout=10):
                print(f"[OK]      {label} found ({path})")
                ok += 1
        except urllib.error.HTTPError as e:
            tag = "[WARN]" if e.code == 404 else f"[ERR {e.code}]"
            print(f"{tag:9} {label} not found at {path}")
            # Heuristic: 404 → warn (matches [WARN] tag), other errors → err (matches [ERR] tag)
            if e.code == 404:
                warn += 1
            else:
                err += 1

    # --- Verdict ---
    if err == 0 and warn <= 1:
        verdict = "Ready"
    elif warn >= 2:
        verdict = "Warning"
    else:
        verdict = "Missing"

    print(f"\n{'='*40}")
    print(f"Verdict: {verdict}")
    print(f"  + {ok} check(s) passed, - {warn} warning(s), x {err} error(s)")
    if err == 0 and warn == 0:
        print("  This repo looks beginner-friendly!")
    print(f"{'='*40}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python checker.py owner/repo | python checker.py /path/to/repo")
        sys.exit(1)

    arg = sys.argv[1]

    # Determine if arg is a local path or a GitHub slug
    if os.path.isdir(arg):
        check_local(arg)
    else:
        # Strip GitHub URL prefix if provided
        repo_slug = arg.strip().removeprefix("https://github.com/").strip("/")
        if "/" in repo_slug:
            check_repo(repo_slug)
        else:
            print(f"[ERROR] Could not interpret argument as a local path or 'owner/repo': {arg}")
            sys.exit(1)
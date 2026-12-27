import json
import sys
import urllib.error
import urllib.request


def check_repo(repo_slug: str) -> None:
    repo_slug = repo_slug.strip().removeprefix("https://github.com/").strip("/")
    api_url = f"https://api.github.com/repos/{repo_slug}"
    req = urllib.request.Request(api_url, headers={"User-Agent": "sosc-readiness-checker"})

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            meta = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"[ERROR] Could not fetch {repo_slug} (HTTP {e.code})")
        return

    print(f"Checking: {repo_slug}")
    if meta.get("archived"):
        print("[WARN]    Repository is archived")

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
        except urllib.error.HTTPError as e:
            tag = "[WARN]" if e.code == 404 else f"[ERR {e.code}]"
            print(f"{tag:9} {label} not found at {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python checker.py owner/repo")
        sys.exit(1)
    check_repo(sys.argv[1])
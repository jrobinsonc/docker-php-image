#!/usr/bin/env python3
"""Report when the list of PHP versions in docker-bake.hcl is out of date.

Prints one line per problem. With --create it also opens a GitHub issue for each
one that has no issue yet, open or closed. It never changes the version list.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

RELEASES_URL = "https://www.php.net/releases/branches.php"
ROOT = Path(__file__).resolve().parent.parent


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def parse_date(timestamp):
    return datetime.date.fromisoformat(timestamp[:10])


def is_released(branch, today):
    """True for a stable release; alphas, betas and release candidates don't count."""
    return (
        branch["state"] in ("stable", "security", "eol")
        and re.fullmatch(r"\d+\.\d+\.\d+", branch["latest"] or "") is not None
        and parse_date(branch["initial_release"]) <= today
    )


def find_problems(versions, branches, today):
    """Return (key, title) pairs. The key identifies the version and the reason."""
    by_version = {branch["branch"]: branch for branch in branches}
    problems = []
    for version in versions:
        end = parse_date(by_version[version]["security_support_end"])
        if today > end:
            problems.append((f"eol:{version}", f"PHP {version} reached end-of-life on {end}"))
    newest = max(map(version_key, versions))
    for version, branch in sorted(by_version.items(), key=lambda item: version_key(item[0])):
        if version_key(version) > newest and is_released(branch, today):
            problems.append((f"released:{version}", f"PHP {version} has been released"))
    return problems


def listed_versions():
    """Read the version list from the bake file, the only place it is kept."""
    bake = subprocess.run(
        ["docker", "buildx", "bake", "--print"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    targets = json.loads(bake.stdout)["target"].values()
    return sorted({target["args"]["PHP_VERSION"] for target in targets}, key=version_key)


def create_issues(problems):
    listing = subprocess.run(
        ["gh", "issue", "list", "--state", "all", "--limit", "100000", "--json", "body"],
        check=True, capture_output=True, text=True,
    )
    existing = [issue["body"] for issue in json.loads(listing.stdout)]
    for key, title in problems:
        marker = f"<!-- php-version-check:{key} -->"
        if any(marker in body for body in existing):
            continue
        body = (
            f"{title}, according to {RELEASES_URL}\n\n"
            "Edit `PHP_VERSIONS` in `docker-bake.hcl` and the README by hand.\n\n"
            f"{marker}"
        )
        subprocess.run(["gh", "issue", "create", "--title", title, "--body", body],
                       check=True, stdout=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--releases", default=RELEASES_URL, help="URL of the release data")
    parser.add_argument("--versions", nargs="+", help="default: read from docker-bake.hcl")
    parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today())
    parser.add_argument("--create", action="store_true", help="open GitHub issues")
    args = parser.parse_args()

    try:
        with urllib.request.urlopen(args.releases, timeout=30) as response:
            branches = json.load(response)
        problems = find_problems(args.versions or listed_versions(), branches, args.today)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot check PHP versions: {error!r}")

    for _, title in problems:
        print(title)
    if args.create and problems:
        create_issues(problems)


if __name__ == "__main__":
    main()

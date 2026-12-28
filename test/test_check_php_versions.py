import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check-php-versions.py"


def branch(version, released, security_end, state="stable", latest=None):
    """One entry, shaped like https://www.php.net/releases/branches.php."""
    return {
        "branch": version,
        "latest": latest or f"{version}.1",
        "state": state,
        "initial_release": f"{released}T00:00:00+00:00",
        "security_support_end": f"{security_end}T00:00:00+00:00",
    }


RELEASES = [
    branch("8.4", "2024-11-21", "2028-12-31"),
    branch("8.3", "2023-11-23", "2027-12-31", state="security"),
    branch("8.2", "2022-12-08", "2026-12-31", state="security"),
]


class CheckPhpVersions(unittest.TestCase):
    def check(self, versions, today, releases=RELEASES, extra=(), env=None):
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "branches.json"
            sample.write_text(releases if isinstance(releases, str) else json.dumps(releases))
            return subprocess.run(
                [sys.executable, str(SCRIPT), "--releases", sample.as_uri(),
                 "--versions", *versions, "--today", today, *extra],
                capture_output=True, text=True, env=env,
            )

    def titles(self, *args, **kwargs):
        result = self.check(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.splitlines()

    def test_listed_version_past_end_of_life_is_reported_with_its_date(self):
        self.assertEqual(
            self.titles(["8.3", "8.4"], today="2028-01-01"),
            ["PHP 8.3 reached end-of-life on 2027-12-31"],
        )

    def test_listed_version_is_supported_through_its_end_date(self):
        self.assertEqual(self.titles(["8.3", "8.4"], today="2027-12-31"), [])

    def test_newer_released_version_is_reported(self):
        self.assertEqual(
            self.titles(["8.3"], today="2026-12-27"),
            ["PHP 8.4 has been released"],
        )

    def test_older_unlisted_and_unreleased_versions_are_ignored(self):
        releases = RELEASES + [
            branch("8.5", "2025-11-20", "2029-12-31", state="future"),
            branch("8.6", "2026-11-19", "2030-12-31", latest="8.6.0RC1"),
            branch("8.7", "2027-11-25", "2031-12-31"),
            {"branch": "3.0", "latest": None, "state": None,
             "initial_release": None, "security_support_end": "2000-10-20T00:00:00+00:00"},
        ]
        self.assertEqual(self.titles(["8.3", "8.4"], today="2026-12-27", releases=releases), [])

    def test_unreadable_schedule_fails_and_reports_nothing(self):
        cases = {
            "not JSON": "<html>503</html>",
            "wrong shape": '{"error": "nope"}',
            "listed version missing": json.dumps(RELEASES[:1]),
        }
        for name, releases in cases.items():
            with self.subTest(name):
                result = self.check(["8.3", "8.4"], today="2030-01-01", releases=releases)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("Cannot check PHP versions", result.stderr)

    def create(self, existing_bodies):
        """Run with --create against a fake gh, and return the issues it was asked to open."""
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "existing.json"
            existing.write_text(json.dumps([{"body": body} for body in existing_bodies]))
            created = Path(tmp) / "created.jsonl"
            gh = Path(tmp) / "gh"
            gh.write_text(
                f"#!{sys.executable}\n"
                "import json, pathlib, sys\n"
                "args = sys.argv[1:]\n"
                "if args[:2] == ['issue', 'list']:\n"
                "    assert args[args.index('--state') + 1] == 'all'\n"
                f"    print(pathlib.Path({str(existing)!r}).read_text())\n"
                "else:\n"
                f"    with open({str(created)!r}, 'a') as log:\n"
                "        log.write(json.dumps(args) + '\\n')\n"
            )
            gh.chmod(0o755)
            env = {**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}"}
            self.titles(["8.3"], today="2028-01-01", extra=["--create"], env=env)
            if not created.exists():
                return []
            return [json.loads(line) for line in created.read_text().splitlines()]

    def test_creates_one_issue_per_problem_and_none_on_the_next_run(self):
        first = self.create(existing_bodies=[])
        self.assertEqual(
            [args[args.index("--title") + 1] for args in first],
            ["PHP 8.3 reached end-of-life on 2027-12-31", "PHP 8.4 has been released"],
        )
        bodies = [args[args.index("--body") + 1] for args in first]
        self.assertEqual(self.create(existing_bodies=bodies), [])


if __name__ == "__main__":
    unittest.main()

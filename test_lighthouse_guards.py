#!/usr/bin/env python3
"""Prove that each guard added for the Chrome DevTools findings can FAIL.

A guard that cannot fail is decoration. This is the negative test for
the three checks added on 2026-12-07, plus the one that was PROMOTED
from a warning to an error.

    python3.12 test_lighthouse_guards.py

It breaks each defect in turn, in the BUILT output, and requires the
corresponding check to fail. Then it restores the output and requires
every check to pass again.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PYTHON = sys.executable

FAILURES = []


def run_qa() -> tuple:
    """Run qa.py and return (exit_code, output)."""
    r = subprocess.run(
        [PYTHON, str(ROOT / "qa.py")], cwd=ROOT, capture_output=True, text=True, timeout=600
    )
    return r.returncode, r.stdout + r.stderr


def break_it(desc, mutate, expect):
    """Break one defect in the built output and require the check to
    catch it."""
    targets = list(DIST.rglob("*.html"))
    backups = {}
    try:
        for p in targets:
            backups[p] = p.read_text(encoding="utf-8")
            mutated = mutate(p.read_text(encoding="utf-8"), p)
            if mutated != p.read_text(encoding="utf-8"):
                p.write_text(mutated, encoding="utf-8")
        code, out = run_qa()
        if expect in out and code != 0:
            print(f"  PASS  {desc}")
            print(f"          the build failed with {expect!r}")
            return True
        print(f"  FAIL  {desc}")
        print(f"          the build did NOT fail with {expect!r} (exit {code})")
        for line in out.splitlines():
            if "ERROR" in line or "FAIL" in line:
                print(f"          {line.strip()[:130]}")
        return False
    finally:
        for p, content in backups.items():
            p.write_text(content, encoding="utf-8")


def main():
    print("=" * 72)
    print("Negative test: each guard added for the Chrome DevTools findings")
    print("=" * 72)
    print()

    if not DIST.exists():
        print("  dist/ does not exist - run build_all.py first")
        return 1

    # 0. The baseline: everything passes.
    code, out = run_qa()
    if code != 0:
        print("  FAIL  the baseline does not pass")
        for line in out.splitlines():
            if "ERROR" in line:
                print(f"          {line.strip()[:130]}")
        return 1
    print("  PASS  the baseline passes, so any failure below is the guard working")
    print()

    # 1. The heading jump. It was a WARNING and could not fail the
    #    build; it is now an error.
    def break_heading(html, path):
        if "aware" in str(path) and path.name == "index.html":
            # Re-introduce the footer that skipped a level.
            return html.replace(
                '<h2 class="gc-visually-hidden">Site footer</h2>',
                "",
            ).replace(
                '<div class="gc-footer-grid">',
                '<h4 class="gc-footer-grid">',
            ).replace(
                "</div>\n    <div class=\"gc-footer-bottom\">",
                "</h4>\n    <div class=\"gc-footer-bottom\">",
            )
        return html

    FAILURES.append(
        break_it(
            "a heading that skips a level fails the build",
            break_heading,
            "heading jump",
        )
    )
    print()

    # 2. A dt/dd outside a dl.
    def break_dl(html, path):
        return html.replace("<dl class=\"gc-readout\">", "<div class=\"gc-readout\">").replace(
            "</dl>", "</div>"
        )

    FAILURES.append(
        break_it(
            "a dt/dd outside a dl fails the build",
            break_dl,
            "outside a dl",
        )
    )
    print()

    # 3. The logo's accessible name naming the wrong brand.
    def break_logo(html, path):
        if "docs" in str(path) and path.name == "index.html":
            return html.replace(
                'aria-label="AWARE — by GoodCISO, home"',
                'aria-label="GoodCISO"',
            )
        return html

    FAILURES.append(
        break_it(
            "a logo announcing the wrong brand fails the build",
            break_logo,
            "accessible name",
        )
    )
    print()

    # 4. A mistyped AI-crawler token. `GoogleExtended` matched nothing,
    #    and NOTHING in the build could see it - the file parses as
    #    valid robots.txt either way.
    def break_robots(html, path):
        return html

    robots = DIST / "corporate" / "robots.txt"
    if robots.exists():
        original_robots = robots.read_text(encoding="utf-8")
        try:
            robots.write_text(
                original_robots.replace("Google-Extended", "GoogleExtended"),
                encoding="utf-8",
            )
            code, out = run_qa()
            if "matches no crawler" in out or "does not declare" in out:
                print("  PASS  a mistyped AI-crawler token fails the build")
                print("          robots.txt is checked against the crawlers' own spelling")
                FAILURES.append(True)
            else:
                print("  FAIL  a mistyped AI-crawler token does NOT fail the build")
                FAILURES.append(False)
        finally:
            robots.write_text(original_robots, encoding="utf-8")
    print()

    # 5. The demo's runtime markup - the JS, not the HTML.
    js = DIST / "demo" / "assets" / "playground.js"
    if js.exists():
        original = js.read_text(encoding="utf-8")
        try:
            js.write_text(
                original.replace(
                    '\'<dl class="gc-readout">\'', '\'<div class="gc-readout">\''
                ),
                encoding="utf-8",
            )
            code, out = run_qa()
            if "still wraps dt/dd in a div" in out or "does not build a dl" in out:
                print("  PASS  the demo's runtime markup breaking fails the build")
                print("          the playground JS is checked, not just the HTML")
                FAILURES.append(True)
            else:
                print("  FAIL  the demo's runtime markup breaking does NOT fail the build")
                FAILURES.append(False)
        finally:
            js.write_text(original, encoding="utf-8")
    print()

    # And the output must be restored and passing.
    code, out = run_qa()
    if code == 0:
        print("  PASS  the built output is restored and the build passes again")
    else:
        print("  FAIL  the built output was not restored")
        for line in out.splitlines():
            if "ERROR" in line:
                print(f"          {line.strip()[:130]}")
        FAILURES.append(False)

    print()
    print("=" * 72)
    passed = sum(1 for f in FAILURES if f)
    print(f"{passed}/{len(FAILURES)} guard(s) proven able to fail")
    print("=" * 72)
    return 0 if passed == len(FAILURES) else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Prove the structured-data and sitemap-lastmod guards can fail.

A guard that cannot fail is not a guard. Each check below breaks one
condition in turn and requires the guard to FAIL.

Run: python3.12 test_structured_data_guards.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
DIST = ROOT / "dist"


def run_qa() -> tuple[int, str]:
    r = subprocess.run(
        [sys.executable, str(ROOT / "qa.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=600,
    )
    return r.returncode, r.stdout + r.stderr


def guard_output(out: str, name: str) -> str:
    """The FAIL line for a named guard."""
    for line in out.split("\n"):
        if line.startswith("[FAIL]") and name in line:
            return line
    return ""


def html_files() -> list[Path]:
    return sorted(DIST.rglob("*.html"))


def restore(paths: list[Path], contents: dict[Path, str]):
    for p in paths:
        p.write_text(contents[p], encoding="utf-8")


def main() -> int:
    # The PRECONDITION. A complete build needs BOTH steps: build_all.py
    # writes the pages and netlify_config.py writes the netlify.toml,
    # the llms.txt files and the analytics function. Running against a
    # half-build means no netlify.toml and no llms.txt, and the guards
    # fail for reasons that have nothing to do with the mutation under
    # test.
    #
    # That is the failure mode this file exists to catch, so it must
    # not have it itself.
    missing = []
    if not DIST.exists():
        missing.append("dist/")
    else:
        for site in ("corporate", "aware", "docs", "demo"):
            root = DIST / site
            if not root.exists():
                missing.append(f"dist/{site}/")
                continue
            if not (root / "netlify.toml").exists():
                missing.append(f"dist/{site}/netlify.toml")
            if not (root / "llms.txt").exists():
                missing.append(f"dist/{site}/llms.txt")
    if missing:
        print("FAIL  the build is incomplete - these are missing:")
        for m in missing:
            print("        ", m)
        print("      Run: python3.12 build_all.py && python3.12 netlify_config.py")
        return 1

    failures = 0
    checks = 0

    def expect_fail(label: str, needle: str, mutate) -> None:
        """Apply a mutation, require the guard to fail, then restore."""
        nonlocal failures, checks
        checks += 1
        targets = html_files()
        saved = {p: p.read_text(encoding="utf-8") for p in targets}
        tomls = sorted(DIST.rglob("netlify.toml"))
        saved_toml = {p: p.read_text(encoding="utf-8") for p in tomls}
        # The sitemaps too. Without this, a sitemap mutation leaked
        # into the NEXT check - and the test failed for the wrong
        # reason, which is the failure mode this file exists to catch.
        sitemaps = sorted(DIST.rglob("sitemap.xml"))
        saved_sm = {p: p.read_text(encoding="utf-8") for p in sitemaps}
        try:
            mutate(targets, tomls)
            code, out = run_qa()
            line = guard_output(out, needle)
            if code == 0:
                print(f"FAIL  {label}: the build PASSED - the guard did not fire")
                failures += 1
                return
            if not line:
                print(f"FAIL  {label}: it failed, but not on the {needle!r} guard")
                failures += 1
                return
            print(f"PASS  {label}")
            print(f"        -> {line.strip()}")
        finally:
            restore(targets, saved)
            for p, c in saved_toml.items():
                p.write_text(c, encoding="utf-8")
            for p, c in saved_sm.items():
                p.write_text(c, encoding="utf-8")

    # ------------------------------------------------------------------
    # The structured-data guard
    # ------------------------------------------------------------------

    def drop_jsonld(targets, tomls):
        p = targets[0]
        body = p.read_text(encoding="utf-8")
        body = re.sub(
            r'<script type="application/ld\+json"[^>]*>.*?</script>',
            "", body, flags=re.S,
        )
        p.write_text(body, encoding="utf-8")

    expect_fail(
        "a page with no JSON-LD is caught", "structured data", drop_jsonld,
    )

    def break_json(targets, tomls):
        p = targets[0]
        body = p.read_text(encoding="utf-8")
        body = re.sub(
            r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)',
            lambda m: m.group(1) + "{not json" + m.group(3),
            body, flags=re.S,
        )
        p.write_text(body, encoding="utf-8")

    expect_fail(
        "a malformed JSON-LD block is caught", "structured data", break_json,
    )

    def stale_hash(targets, tomls):
        # Remove the hash that permits THIS site's JSON-LD. The browser
        # would silently drop the structured data - the page would LOOK
        # like it has it, which is worse than not having it.
        for t in tomls:
            body = t.read_text(encoding="utf-8")
            body = re.sub(r"sha256-[A-Za-z0-9+/=]+", "sha256-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=", body)
            t.write_text(body, encoding="utf-8")

    expect_fail(
        "a stale CSP hash is caught", "structured data", stale_hash,
    )

    def wrong_type(targets, tomls):
        p = targets[0]
        body = p.read_text(encoding="utf-8")
        m = re.search(
            r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)',
            body, flags=re.S,
        )
        if not m:
            return
        payload = json.loads(m.group(2))
        for node in payload.get("@graph", []):
            node["@type"] = "Nonsense"
        new = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        body = body[:m.start(2)] + new + body[m.end(2):]
        p.write_text(body, encoding="utf-8")

    expect_fail(
        "a JSON-LD with no recognised type is caught", "structured data", wrong_type,
    )

    # ------------------------------------------------------------------
    # The sitemap-lastmod guard
    # ------------------------------------------------------------------

    def drop_lastmod(targets, tomls):
        for sm in sorted(DIST.rglob("sitemap.xml")):
            body = sm.read_text(encoding="utf-8")
            body = re.sub(r"\s*<lastmod>.*?</lastmod>", "", body, flags=re.S)
            sm.write_text(body, encoding="utf-8")

    expect_fail(
        "a sitemap URL with no <lastmod> is caught", "sitemap lastmod", drop_lastmod,
    )

    def bad_lastmod(targets, tomls):
        for sm in sorted(DIST.rglob("sitemap.xml")):
            body = sm.read_text(encoding="utf-8")
            body = re.sub(r"<lastmod>.*?</lastmod>", "<lastmod>not-a-date</lastmod>", body)
            sm.write_text(body, encoding="utf-8")

    expect_fail(
        "a malformed <lastmod> is caught", "sitemap lastmod", bad_lastmod,
    )

    def too_many_hashes(targets, tomls):
        # Chrome accepts AT MOST TWO hash sources in one CSP directive.
        # A third is rejected, and every hash in an over-long list is
        # IGNORED - so the structured data is silently dropped on every
        # page while the page looks like it has it.
        #
        # This is the defect that shipped once. It is invisible in the
        # HTML: the JSON-LD is present, the page looks right, and the
        # only symptom is a console error.
        import hashlib as _h
        import base64 as _b
        for t in tomls:
            body = t.read_text(encoding="utf-8")
            # The extra hashes must be DISTINCT. Chrome counts distinct
            # sources in the list, not the list's length - five
            # identical hashes are one source. (They were identical the
            # first time, and the guard's `set` collapsed them, so the
            # count stayed at 2 and the test passed for the wrong
            # reason.)
            extra = " ".join(
                "sha256-" + _b.b64encode(
                    _h.sha256(f"extra-{i}".encode()).digest()
                ).decode()
                for i in range(5)
            )
            body = body.replace("script-src 'self'", "script-src 'self' " + extra)
            t.write_text(body, encoding="utf-8")

    expect_fail(
        "a CSP with more than two hashes is caught", "structured data", too_many_hashes,
    )

    def unquote_the_hashes(targets, tomls):
        # Chrome's source-list parser treats certain characters as
        # DELIMITERS between sources. A base64 hash can contain '+' and
        # '/', and an unquoted '+' ends the source - so Chrome rejects
        # the whole list and IGNORES every hash in it. The structured
        # data is then dropped on every page, while the page looks
        # exactly like it has it.
        #
        # This is the defect that shipped twice: once with 57 hashes
        # (over the limit) and once unquoted.
        for t in tomls:
            body = t.read_text(encoding="utf-8")
            body = body.replace("'sha256-", "sha256-")
            t.write_text(body, encoding="utf-8")

    expect_fail(
        "an UNQUOTED hash is caught", "structured data", unquote_the_hashes,
    )

    # ------------------------------------------------------------------
    # The subresource-integrity guard
    # ------------------------------------------------------------------

    def strip_the_integrity(targets, tomls):
        # A subresource with no integrity attribute would execute if it
        # were replaced. The lift from
        # GoogleChrome/modern-web-guidance says set integrity,
        # crossorigin and referrerpolicy together on every subresource.
        for p in targets:
            body = p.read_text(encoding="utf-8")
            body = re.sub(r'\s+integrity="[^"]*"', "", body)
            p.write_text(body, encoding="utf-8")

    expect_fail(
        "a subresource with no integrity is caught", "subresource integrity", strip_the_integrity,
    )

    def empty_the_integrity(targets, tomls):
        # An EMPTY integrity attribute is worse than none: the browser
        # REFUSES the asset, so the page loses its stylesheet.
        for p in targets:
            body = p.read_text(encoding="utf-8")
            body = re.sub(r'integrity="[^"]*"', 'integrity=""', body)
            p.write_text(body, encoding="utf-8")

    expect_fail(
        "an EMPTY integrity attribute is caught", "subresource integrity", empty_the_integrity,
    )

    def stale_the_integrity(targets, tomls):
        # A STALE hash is as bad as no hash: the browser refuses the
        # asset. This is the case that happens for real - a deploy that
        # changes an asset without re-rendering the pages that use it.
        for p in targets:
            body = p.read_text(encoding="utf-8")
            body = re.sub(
                r'integrity="sha384-[^"]*"',
                'integrity="sha384-AAAA" + "A" * 40 + "="',
                body,
            )
            p.write_text(body, encoding="utf-8")

    expect_fail(
        "a STALE integrity hash is caught", "subresource integrity", stale_the_integrity,
    )

    # ------------------------------------------------------------------
    # The clean build must still pass
    # ------------------------------------------------------------------
    checks += 1
    code, out = run_qa()
    if code == 0:
        print("PASS  the restored build passes every guard")
    else:
        print("FAIL  the restored build does NOT pass - a guard is not restoring cleanly")
        print(out[-2500:])
        failures += 1

    print()
    print("=" * 68)
    if failures:
        print(f"[FAIL] structured-data guards  {failures} of {checks} checks failed")
        print("=" * 68)
        return 1
    print(f"[PASS] structured-data guards  every check fails when it should")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    sys.exit(main())

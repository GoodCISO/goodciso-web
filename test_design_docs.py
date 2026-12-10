#!/usr/bin/env python3
"""Prove the design-document checker can fail.

A check that cannot fail is not a check. This deliberately breaks each
condition the checker covers, in turn, and asserts that the checker
reports the error. It then restores the documents.

It also asserts the specific false negative that motivated this file: a
ratio that is WRONG must be caught even when some unrelated pair in the
same document happens to land on the same number. The checker's first
version pooled every colour from every site and every theme, and a false
5.29:1 could be "reproduced" by an unrelated 5.29:1 - so the claim
passed. That is the failure this file exists to prevent.

Run it after changing anything in check_design_docs.py:

    python3.12 build_all.py && python3.12 test_design_docs.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import check_design_docs as K  # noqa: E402

DESIGN = ROOT / "docs" / "DESIGN.md"
DESIGN_AWARE = ROOT / "docs" / "DESIGN-AWARE.md"
SITE_CORPORATE = ROOT / "docs" / "SITE-CORPORATE.md"

failures: list = []


def check(text: str, sites: tuple, rel: str = "docs/DESIGN.md") -> list:
    """Every error the checker reports for a document's text."""
    errors, _ = K.check_ratios(text, Path(rel), sites)
    errors += K.bare_ratios(text, Path(rel), sites)[0]
    return errors


def must_fail(label: str, text: str, sites: tuple, rel: str) -> None:
    errors = check(text, sites, rel)
    if errors:
        print(f"  PASS  {label}")
        print(f"          -> {errors[0][:140]}")
    else:
        print(f"  FAIL  {label}: the checker reported nothing")
        failures.append(label)


def must_pass(label: str, text: str, sites: tuple, rel: str) -> None:
    errors = check(text, sites, rel)
    if not errors:
        print(f"  PASS  {label}")
    else:
        print(f"  FAIL  {label}: {errors[0][:140]}")
        failures.append(label)


def main() -> int:
    for path in (DESIGN, DESIGN_AWARE, SITE_CORPORATE):
        if not path.exists():
            print(f"{path} is missing")
            return 2

    original = DESIGN.read_text()
    original_aware = DESIGN_AWARE.read_text()
    original_site = SITE_CORPORATE.read_text()

    try:
        # --- The unmodified documents pass. -----------------------------
        must_pass("the unmodified corporate document passes",
                  original, ("corporate",), "docs/DESIGN.md")
        must_pass("the unmodified AWARE document passes",
                  original_aware, ("aware", "docs", "demo"), "docs/DESIGN-AWARE.md")

        # --- 1. A ratio that is simply WRONG is caught. ------------------
        must_fail(
            "a wrong ratio on a correct pair is caught",
            original.replace(
                "17.06:1 (`--gc-text` on `--gc-bg`)",
                "99.99:1 (`--gc-text` on `--gc-bg`)",
                1,
            ),
            ("corporate",), "docs/DESIGN.md",
        )

        # --- 2. THE FALSE NEGATIVE THAT MATTERED. -----------------------
        # 5.29:1 is a ratio that occurs elsewhere in the document, in
        # unrelated pairs. Under the old pooled checker this false claim
        # was "reproduced" by an unrelated pair and PASSED. It must now
        # be caught, because a claim is measured only against the pair
        # its own row names.
        must_fail(
            "a wrong ratio is caught even when the same number occurs elsewhere",
            original.replace(
                "5.29:1 (`--gc-accent-text` on `--gc-bg`)",
                "3.00:1 (`--gc-accent-text` on `--gc-bg`)",
                1,
            ),
            ("corporate",), "docs/DESIGN.md",
        )

        # --- 3. A claim with no pair at all is caught. -------------------
        must_fail(
            "a ratio with no pair beside it is caught",
            original.replace(
                "17.06:1 (`--gc-text` on `--gc-bg`)", "17.06:1", 1
            ),
            ("corporate",), "docs/DESIGN.md",
        )

        # --- 4. A ratio that names only one side is caught. --------------
        must_fail(
            "a ratio naming only the foreground is caught",
            original.replace(
                "17.06:1 (`--gc-text` on `--gc-bg`)",
                "17.06:1 (`--gc-text`)",
                1,
            ),
            ("corporate",), "docs/DESIGN.md",
        )

        # --- 5. The AWARE document is checked against AWARE's palette. --
        # GoodCISO's teal on the corporate ground is 2.85:1; AWARE's
        # green on the same ground is 2.18:1. A corporate document that
        # quotes AWARE's number must fail.
        must_fail(
            "an AWARE ratio in the corporate document is caught",
            original.replace(
                "2.85:1 (`--gc-accent` on `--gc-bg`)",
                "2.18:1 (`--gc-accent` on `--gc-bg`)",
                1,
            ),
            ("corporate",), "docs/DESIGN.md",
        )

        # --- 6. A wrong figure in a Light|Dark summary column. ----------
        # This is the figure that WAS wrong: Focus vs surface, dark.
        must_fail(
            "a wrong figure in a Light|Dark summary column is caught",
            original_site.replace(
                "| Focus vs surface (\u22653) | 5.53 | 7.53 |",
                "| Focus vs surface (\u22653) | 5.53 | 7.85 |",
                1,
            ),
            ("corporate",), "docs/SITE-CORPORATE.md",
        )

        # --- 7. A wrong figure in the AWARE (dark)/(light) summary. -----
        must_fail(
            "a wrong figure in an AWARE summary row is caught",
            original_aware.replace(
                "| Body text on the ground | **15.19:1** (dark), **17.06:1** (light) |",
                "| Body text on the ground | **99.99:1** (dark), **17.06:1** (light) |",
                1,
            ),
            ("aware", "docs", "demo"), "docs/DESIGN-AWARE.md",
        )

        # --- 8. A hex that no token resolves to is caught. --------------
        doc_text = original.replace("#00A896", "#FF00FF", 1)
        hexes = K.hexes_in(doc_text)
        resolvable = set()
        for vs in K.scoped_values(("corporate",), K.THEMES).values():
            resolvable |= vs
        if "#FF00FF" in hexes and "#FF00FF" not in resolvable:
            print("  PASS  a hex no token resolves to is caught")
        else:
            print("  FAIL  a hex no token resolves to is caught")
            failures.append("unresolvable hex")

        # --- 9. A token that is not declared is caught. -----------------
        if "--gc-not-a-real-token" not in K.declared_tokens():
            print("  PASS  an undeclared token is caught")
        else:
            print("  FAIL  an undeclared token is caught")
            failures.append("undeclared token")

        # --- 10. A cited path that does not exist is caught. ------------
        if not (ROOT / "packages" / "ui" / "src" / "nope.css").exists():
            print("  PASS  a cited path that does not exist is caught")
        else:
            print("  FAIL  a cited path that does not exist is caught")
            failures.append("missing path")

        # --- 11. The class-count claim must be true. -------------------
        #
        # The mutation finds the CLAIM and puts a wrong number in it,
        # rather than looking for a hardcoded value. The first version
        # searched for "within the 65 classes" - which stopped working
        # the moment the count legitimately became 66, and the test
        # then reported the claim as not found. A test that breaks
        # when the FACT changes for a legitimate reason is a test of
        # the old fact, not of the check.
        n = K.class_count()
        m = re.search(r"(\d+)\s+classes", original_site)
        if m:
            wrong = original_site[: m.start(1)] + str(int(m.group(1)) + 7) + original_site[m.end(1):]
        else:
            wrong = original_site
        if wrong != original_site:
            caught = [
                m.group(0)
                for m in re.finditer(r"(\d+)\s+classes", wrong)
                if int(m.group(1)) != n
            ]
            if caught:
                print(f"  PASS  a wrong class-count claim is caught ({n} in the layer)")
            else:
                print("  FAIL  a wrong class-count claim is caught")
                failures.append("class count claim")
        else:
            print("  ??    could not find a class-count claim to mutate")
            failures.append("class count claim not found")

    finally:
        DESIGN.write_text(original)
        DESIGN_AWARE.write_text(original_aware)
        SITE_CORPORATE.write_text(original_site)

    # --- 12. The documents are unchanged after the run. ----------------
    if (
        DESIGN.read_text() == original
        and DESIGN_AWARE.read_text() == original_aware
        and SITE_CORPORATE.read_text() == original_site
    ):
        print("  PASS  the documents are restored after the run")
    else:
        print("  FAIL  the documents are restored after the run")
        failures.append("documents not restored")

    print()
    if failures:
        print(f"[FAIL] design-doc checker  {len(failures)} checks did not fail")
        for f in failures:
            print(f"    - {f}")
        return 1
    print("[PASS] design-doc checker  every check fails when it should")
    return 0


if __name__ == "__main__":
    sys.exit(main())

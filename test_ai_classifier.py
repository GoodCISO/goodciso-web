#!/usr/bin/env python3
"""Test the collector's AI-referral classification.

The classification is DERIVED from the referrer, so the question it must
answer is narrow and precise: given a referrer, which assistant sent it -
or none.

It is tested here against the real function source, by extracting the
classifier and running it, rather than by asserting that the string
"classifyAssistant" appears in the file. A guard that only checks for a
name in the source cannot tell a working classifier from a stub.

Three properties are checked:

  1. A referral from a known assistant is classified as that assistant.
  2. A referral from an unknown host is NOT classified. The safe default
     matters: a referral from somewhere we do not recognise must not be
     reported as an assistant that did not refer.
  3. The classification is derived, not collected. It must not read
     anything the client sends as an "ai" field, or it would be a value
     the site asserted about itself rather than one it observed.

The function runs under Node, so the test drives it there.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FN = ROOT / "netlify" / "functions" / "analytics.mjs"
# Node is on the PATH on the CI runner; on this machine it is installed
# under Homebrew. Prefer the PATH, and fall back to the Homebrew prefix.
NODE = shutil.which("node") or "/opt/homebrew/bin/node"

# The referrers that must be classified, and the assistant each maps to.
MUST_CLASSIFY = [
    ("https://chatgpt.com/", "chatgpt"),
    ("https://chat.openai.com/c/abc", "chatgpt"),
    ("https://openai.com/", "chatgpt"),
    ("https://claude.ai/chat/abc", "claude"),
    ("https://www.claude.ai/", "claude"),
    ("https://anthropic.com/", "claude"),
    ("https://www.perplexity.ai/search", "perplexity"),
    ("https://perplexity.ai/", "perplexity"),
    ("https://gemini.google.com/app", "gemini"),
    ("https://copilot.microsoft.com/", "copilot"),
    ("https://you.com/", "you"),
    ("https://duckduckgo.com/", "duckduckgo"),
]

# The referrers that must NOT be classified.
MUST_NOT_CLASSIFY = [
    "",
    "https://goodciso.org/",
    "https://news.ycombinator.com/",
    "https://www.google.com/",
    "not a url",
    "https://chatai.com/",  # a different host, one character away
    "https://notclaude.ai/",  # ends with the name but is not the host
]


def extract_classifier() -> str:
    """The classifier and its list, lifted out of the function source."""
    src = FN.read_text(encoding="utf-8")
    start = src.find("const AI_ASSISTANTS")
    end = src.find("function clean(")
    if start < 0 or end < 0:
        raise SystemExit("could not find the classifier in analytics.mjs")
    return src[start:end]


def run_classifier(refs: list[str]) -> list[str]:
    """Run the real classifier over a list of referrers, under Node."""
    block = extract_classifier()
    script = (
        block
        + "\nconst refs = "
        + json.dumps(refs)
        + ";\nconsole.log(JSON.stringify(refs.map(classifyAssistant)));\n"
    )
    tmp = Path("/tmp/_classify_test.mjs")
    tmp.write_text(script, encoding="utf-8")
    r = subprocess.run(
        [NODE, str(tmp)], capture_output=True, text=True, timeout=60
    )
    if r.returncode != 0:
        raise SystemExit(f"the classifier failed to run: {r.stderr[:400]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def main() -> int:
    failures = []

    print("=== the referrers that must be classified ===")
    got = run_classifier([r for r, _ in MUST_CLASSIFY])
    for (ref, want), have in zip(MUST_CLASSIFY, got):
        ok = have == want
        print(f"  {'PASS' if ok else 'FAIL'}  {ref:42} -> {have!r}")
        if not ok:
            failures.append(f"{ref} should classify as {want}, got {have!r}")

    print()
    print("=== the referrers that must NOT be classified ===")
    got = run_classifier(MUST_NOT_CLASSIFY)
    for ref, have in zip(MUST_NOT_CLASSIFY, got):
        ok = have == ""
        shown = ref or "(empty)"
        print(f"  {'PASS' if ok else 'FAIL'}  {shown:42} -> {have!r}")
        if not ok:
            failures.append(f"{shown} must not be classified, got {have!r}")

    print()
    print("=== the classification must be DERIVED, not collected ===")
    src = FN.read_text(encoding="utf-8")
    code = re.sub(r"//[^\n]*", "", src)
    # The event must derive `ai` from the referrer, not read it from the
    # body. If the client could assert its own assistant, the field would
    # be a claim rather than an observation.
    derived = re.search(r"ai:\s*classifyAssistant\(", code)
    if derived:
        print("  PASS  the `ai` field is derived from the referrer")
    else:
        print("  FAIL  the `ai` field is not derived from the referrer")
        failures.append("the ai field is not derived")

    if re.search(r"ai:\s*clean\(body\.", code):
        print("  FAIL  the `ai` field reads a client-supplied value")
        failures.append("the ai field is client-supplied")
    else:
        print("  PASS  the `ai` field is not client-supplied")

    print()
    if failures:
        print(f"THE CLASSIFIER FAILED: {failures}")
        return 1
    print("Every classification case passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Prove that every site REFLOWS at scaled text.

WHY THIS EXISTS

Every breakpoint in the design system is width-based: max-width 900px,
620px. A visitor who sets their OS text size to 200% or 400% does NOT
get a narrower viewport - they get the SAME viewport with much larger
text in it. So the mobile navigation never engages for them, and the
layout does not reflow.

That is a WCAG 1.4.10 (Reflow) failure: content must not require
two-dimensional scrolling at 320 CSS pixels, which is 1280px at 400%
text.

I measured it in a real browser before the fix:

    the document's scrollWidth: 2762
    the viewport's clientWidth:  1200
    the document scrolls horizontally: true

and the overflowing elements were the header's own - .gc-nav, its
links, .gc-header-actions and the theme toggle.

WHAT WAS WRONG, AND WHY IT IS NOT A MEDIA QUERY

The obvious fix - a breakpoint in `em` - does not work. `em` in a MEDIA
query is relative to the INITIAL font size (16px), not the root
element's font-size, so it does not respond to the OS text-scale
setting. I verified that in the browser: with the root at 64px,
`(max-width: 56.25em)` still did not match.

`em` in a CONTAINER query DOES work, because it is relative to the
container's font size, and the container inherits the root - which the
browser scales. But a container query on an element queries its
ANCESTOR container, never itself, so `container-type` has to be on the
element that CONTAINS the grid. The first attempt put it on the grid
itself, so the query measured a non-container and never matched.

So the fix was three things:
  1. the layout WRAPS - a flex row that does not fit wraps, whatever
     the reason it does not fit;
  2. the grid's columns respond to the CONTAINER's inline size in `em`;
  3. every level of a column can shrink - a flex or grid item's
     default `min-width: auto` stops it shrinking below its content.

AND A PLAIN CSS DEFECT THAT WAS HIDING IN IT

The footer's column headings were changed from h4 to h3, to fix a
heading-order violation - but the footer's TYPOGRAPHY rule still
selected h4. So the footer's h3 fell through to the global `h3` rule
at 1.5rem instead of 0.875rem: a heading a size and a half too large.
The heading ORDER fix and the TYPOGRAPHY selector are two different
selectors, and only one was changed.

WHAT THIS CHECKS

It asks a real browser, at four text scales, whether the document
scrolls horizontally - and it FAILS if it does. A check that cannot
distinguish "the site reflows" from "I measured nothing" is not a
check, so an empty result FAILS too.

It needs the chrome-devtools CLI, the same tool the Lighthouse gate
uses. See scripts/lighthouse_gate.sh for the install.

Run: python3.12 test_reflow.py
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
DIST = ROOT / "dist"
SITES = ["corporate", "aware", "docs", "demo"]
PORT = int(os.environ.get("REFLOW_TEST_PORT", "8897"))

# The scales. 16px is the default root; 32px is 200%; 64px is 400%.
# 48px is 300%, which is the scale at which the footer's heading
# defect surfaced.
SCALES = [16, 32, 48, 64]


def tool() -> str | None:
    for cand in (
        ROOT / "node_modules/.bin/chrome-devtools",
        Path("/tmp/cdt/node_modules/.bin/chrome-devtools"),
    ):
        if cand.exists():
            return str(cand)
    found = shutil.which("chrome-devtools")
    return found


def serve(site: str, port: int) -> list:
    """Serve ONE site at the ROOT of its own server.

    Each site gets its own server, at the root - exactly as production
    does it. The sites' stylesheets are loaded with ABSOLUTE paths:

        <link rel="stylesheet" href="/assets/base.css" ...>

    so a site served at `/corporate/` looks for `/assets/base.css` and
    finds NOTHING. The first version of this check served `dist/` at
    the root and measured each site under a subdirectory - so NO CSS
    LOADED AT ALL, the nav's display was the initial `block`, nothing
    wrapped, and the check called an unstyled page a reflow failure.

    It is the mirror image of the Lighthouse gate's bug: that one
    serves each site at the root of its own server, so the absolute
    paths resolve - and that is why the gate was right and this was
    wrong.
    """
    import http.server
    import socketserver
    import threading

    os.chdir(DIST / site)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", port), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return [srv]


# The last measurement's details, for the failure report. A failure
# that says only "the document scrolls horizontally" is not
# diagnosable.
DIAG: dict = {}


def parse(out: str) -> tuple[str, str]:
    """The scrollWidth/clientWidth and whether it overflows.

    The CLI returns the result as a JSON-encoded STRING inside a
    fenced code block, so the quotes are escaped:

        "{\"sw\":1200,\"cw\":1200,\"over\":false}"

    So: take the fenced block, unescape it, then parse it. That is
    robust to the CLI's formatting - and the first version's regex
    matched nothing, so every measurement reported "the browser
    returned nothing measurable".
    """
    m = re.search(r"```json\s*(.*?)\s*```", out, re.S)
    payload = m.group(1) if m else out
    try:
        data = json.loads(json.loads(payload))
    except Exception:
        try:
            data = json.loads(payload)
        except Exception:
            return "", "the browser returned nothing measurable"
    if not isinstance(data, dict) or "sw" not in data:
        return "", "the browser returned nothing measurable"
    DIAG.clear()
    DIAG.update(data)
    return f"{data['sw']}/{data['cw']}", str(data.get("over", "")).lower()


def measure(cd: str, site: str, root: int, port: int) -> tuple[str, str]:
    """The scrollWidth/clientWidth and whether it overflows."""
    url = f"http://127.0.0.1:{port}/"
    subprocess.run(
        [cd, "navigate_page", "1", "--url", url],
        capture_output=True, text=True, timeout=120,
    )
    time.sleep(1)

    # MEASURE TWICE, AND ACCEPT ONLY WHEN THEY AGREE.
    #
    # The header WRAPS, and the wrap is computed by the layout engine
    # after the fonts load - so a measurement taken while the page is
    # still settling can include a not-yet-reflowed header.
    #
    # I saw it both ways: the same URL measured 1350/1200 in the check
    # and 1200/1200 in the browser a moment later. So the wait is for
    # STABILITY, not for a fixed interval.
    def once() -> tuple[str, str]:
        r = subprocess.run(
            [cd, "evaluate_script",
             "async () => { const de=document.documentElement;"
             f" de.style.fontSize='{root}px';"
             # Wait for the layout to settle. The reflow is computed on
             # the next frame, so a measurement taken immediately can
             # catch the PRE-reflow width - which is what made the same
             # site measure 1216 in the check and 1200 in the browser.
             " await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));"
             " const o={sw:de.scrollWidth, cw:de.clientWidth,"
             " over:de.scrollWidth>de.clientWidth,"
             " url:location.href,"
             " vw:window.innerWidth,"
             " offenders:Array.from(document.querySelectorAll('*'))"
             "  .filter(e=>e.getBoundingClientRect().right>de.clientWidth+1)"
             "  .slice(0,4).map(e=>e.tagName+'.'+String(e.className||'').split(' ')[0]"
             "   +'@'+Math.round(e.getBoundingClientRect().right)"
             "   +' w='+Math.round(e.getBoundingClientRect().width)"
             "   +' parent='+e.parentElement.tagName"
             "   +'.'+String(e.parentElement.className||'').split(' ')[0]"
             "   +' txt='+JSON.stringify((e.textContent||'').trim().slice(0,24))"
             "   +' navDisp='+getComputedStyle(e.closest('nav')).display"
             "   +' navPos='+getComputedStyle(e.closest('nav')).position"
             "   +' navWrap='+getComputedStyle(e.closest('nav')).flexWrap"
             "   +' innerW='+window.innerWidth"
             "   +' mq900='+window.matchMedia('(max-width: 900px)').matches)};"
             " de.style.fontSize='';"
             " await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));"
             " return JSON.stringify(o); }",
             "--pageId", "1"],
            capture_output=True, text=True, timeout=120,
        )
        return parse(r.stdout or r.stderr or "")

    prev = once()
    for _ in range(4):
        time.sleep(0.7)
        current = once()
        if current == prev and current[0]:
            return current
        prev = current
    return prev


def main() -> int:
    if not DIST.exists():
        print("FAIL  no dist/. Run: python3.12 build_all.py && python3.12 netlify_config.py")
        return 1
    for site in SITES:
        if not (DIST / site / "index.html").exists():
            print(f"FAIL  dist/{site}/index.html is missing - the build is incomplete")
            return 1

    cd = tool()
    if not cd:
        print("FAIL  chrome-devtools is not installed.")
        print("      Run: npm i --no-save chrome-devtools-mcp@1.15.0")
        return 1

    failures = 0
    print("Reflow at scaled text")
    print("=" * 74)
    print(
        "The document must not scroll horizontally at any text scale. 32px is\n"
        "200% and 64px is 400% of the default 16px root."
    )
    print()

    # The daemon. Headless, isolated, no usage statistics, no CrUX.
    subprocess.run(
        [cd, "start", "--headless", "--isolated",
         "--no-usage-statistics", "--no-performance-crux"],
        capture_output=True, text=True, timeout=240,
    )
    time.sleep(4)

    for index, site in enumerate(SITES):
        port = PORT + index
        print(f"{site}")
        servers = serve(site, port)
        for root in SCALES:
            ratio, over = measure(cd, site, root, port)
            if not ratio:
                print(f"   FAIL  at a {root}px root: {over}")
                failures += 1
                continue
            if over == "true":
                print(
                    f"   FAIL  at a {root}px root: {ratio} - the document "
                    f"scrolls horizontally"
                )
                print(f"         the URL: {DIAG.get('url', '?')}")
                print(f"         the viewport: {DIAG.get('vw', '?')}")
                print(f"         the offenders: {DIAG.get('offenders', '?')}")
                failures += 1
            else:
                print(f"   PASS  at a {root}px root: {ratio}")
        for srv in servers:
            # Close WITHOUT waiting for the serve loop: the browser
            # keeps the connection open, so `shutdown()` blocks until
            # the request finishes - and it does not, because the
            # browser holds it. That hung the check at the end.
            try:
                srv.server_close()
            except Exception:
                pass
        print()

    try:
        subprocess.run([cd, "stop"], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        pass

    print("=" * 74)
    if failures:
        print(f"[FAIL] reflow  {failures} measurement(s) scrolled horizontally")
        print("=" * 74)
        return 1
    print("[PASS] reflow  every site reflows at every text scale")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    sys.exit(main())

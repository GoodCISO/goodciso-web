#!/usr/bin/env bash
#
# A Lighthouse gate for the four sites.
#
# WHY THIS EXISTS, AND WHY IT IS A BROWSER AND NOT A PARSER
#
# Our QA checks the BUILT HTML. Lighthouse checks the RENDERED page, in
# a real browser. The difference is not academic: two defects got
# through the HTML checks and were only visible in a browser.
#
#   1. The CSP carried 57 hash sources. Chrome accepts AT MOST TWO, and
#      it IGNORES every hash in an over-long list - so the structured
#      data was being dropped on every page, while the page looked
#      exactly like it had it. Nothing in the HTML shows that.
#
#   2. The CSP hash was UNQUOTED. A base64 hash can contain '+' and
#      '/', and an unquoted '+' ends the source in Chrome's parser - so
#      the whole source list was rejected. Again: the HTML is fine, and
#      the page looks fine, and the browser refuses it.
#
# Neither is visible without asking a browser what it actually did.
#
# THE GATE IS ON AUDITS, NOT ON SCORES
#
# A Lighthouse score drifts with machine load: the same commit can score
# 98 on a quiet runner and 94 on a busy one. A score threshold makes CI
# flaky, and a flaky gate gets ignored - which is the failure mode I hit
# with AWARE's pre-push hook, where three false blocks taught every
# agent to reach for --no-verify.
#
# So the gate is on the SPECIFIC audits that must pass. A page that
# passes every audit today must still pass. That is deterministic.
#
# THE SITES ARE SERVED LOCALLY, NOT FROM PRODUCTION
#
# Netlify injects its developer HUD into the HTML it serves for a site
# that is not linked to a repository. Our sites are deployed through the
# API, so the HUD is injected - and our CSP correctly blocks it, which
# is a console error and a Best Practices failure.
#
# That error is an artefact of the HOSTING, not of our code, and it
# would make the gate fail for a reason that has nothing to do with the
# site. Serving the built output locally removes the injection, so the
# gate measures our HTML and nothing else.
#
# The HUD IS still blocked in production, by the CSP, on purpose. That
# is a separate fact and it is asserted in production by
# verify_production.py.
#
# RUN: bash scripts/lighthouse_gate.sh
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SITES="corporate aware docs demo"
PORT="${LIGHTHOUSE_GATE_PORT:-8799}"

if [ ! -d dist ]; then
  echo "FAIL  no dist/. Run: python3.12 build_all.py && python3.12 netlify_config.py"
  exit 1
fi
if [ ! -f dist/corporate/index.html ]; then
  echo "FAIL  dist/corporate/index.html is missing - the build is incomplete"
  exit 1
fi

# The audits that MUST pass. These are the ones that were failing.
#
#   heading-order          - the footer's h4 skipped a level
#   dlitem                 - dt/dd outside a dl
#   label-content-name-mismatch - a logo announcing the WRONG BRAND
#   color-contrast         - the readability floor
#   image-alt              - every image needs a text alternative
#   link-name              - a link must say where it goes
#   meta-viewport          - the mobile viewport
#
# NOT gated: errors-in-console and inspector-issues. Those catch the
# Netlify HUD injection, which is a hosting artefact and is asserted
# separately in production. Gating them would make the gate fail for
# a reason that is not about the site.
REQUIRED_AUDITS="heading-order dlitem label-content-name-mismatch color-contrast image-alt link-name meta-viewport"

# The tool. chrome-devtools-mcp is Google's own, and it drives a real
# Chrome - which is what makes it a browser check rather than a parser.
CD="${CHROME_DEVTOOLS_BIN:-}"
if [ -z "$CD" ]; then
  if [ -x "$ROOT/node_modules/.bin/chrome-devtools" ]; then
    CD="$ROOT/node_modules/.bin/chrome-devtools"
  elif command -v chrome-devtools >/dev/null 2>&1; then
    CD="$(command -v chrome-devtools)"
  else
    echo "FAIL  chrome-devtools is not installed."
    echo "      Run: npm i chrome-devtools-mcp@$CHROME_DEVTOOLS_VERSION"
    exit 1
  fi
fi

# Serve the built sites. Each on its own root, so the relative paths
# work exactly as they do in production.
#
# The PID is captured in the PARENT, not in a command substitution. A
# command substitution is a subshell, and the subshell inherits the
# EXIT trap - so `cleanup` fired when the subshell exited and killed
# the server it had just started. The first version of this script died
# at the first site, silently, because of it.
PIDS=()
cleanup() {
  for p in "${PIDS[@]:-}"; do
    [ -n "$p" ] && kill "$p" 2>/dev/null
  done
}
trap cleanup EXIT

# The port for a site is PORT + its index in SITES, and it is computed
# THE SAME WAY in both loops. The first version used a counter that it
# kept incrementing, so the servers were on 8800-8803 and the gate
# looked for 8804-8807 - and it failed for the wrong reason, which is
# the worst reason for a gate to fail.
port_for() {
  local n=0
  for s in $SITES; do
    n=$((n + 1))
    [ "$s" = "$1" ] && { echo $((PORT + n)); return; }
  done
}

for site in $SITES; do
  port="$(port_for "$site")"
  ( cd "$ROOT/dist/$site" && python3.12 -m http.server "$port" >/dev/null 2>&1 ) &
  PIDS+=("$!")
done
sleep 2

# The daemon. Headless, isolated (a throwaway profile - no personal
# data), no usage statistics and no CrUX: nothing about the run leaves
# the machine.
if ! "$CD" start --headless --isolated --no-usage-statistics --no-performance-crux >/dev/null 2>&1; then
  echo "FAIL  the chrome-devtools daemon would not start"
  exit 1
fi
sleep 3

FAILURES=0
for site in $SITES; do
  port="$(port_for "$site")"
  echo ""
  echo "=== $site ==="
  if ! "$CD" navigate_page 1 --url "http://127.0.0.1:$port/" >/dev/null 2>&1; then
    echo "FAIL  $site: could not navigate"
    FAILURES=$((FAILURES + 1))
    continue
  fi
  sleep 2
  # Verify the browser is on the page we asked for. Auditing the wrong
  # page measures nothing, and the report would still look like a
  # report - so this is checked, not assumed.
  LANDED="$("$CD" list_pages 2>&1 | grep -c "127.0.0.1:$port")"
  if [ "$LANDED" -eq 0 ]; then
    echo "FAIL  $site: the browser is not on http://127.0.0.1:$port/"
    "$CD" list_pages 2>&1 | head -5 | sed 's/^/   /'
    FAILURES=$((FAILURES + 1))
    continue
  fi
  REPORT="$("$CD" lighthouse_audit 1 --mode navigation --output-format md 2>&1)"
  if [ -n "${LIGHTHOUSE_GATE_DEBUG:-}" ]; then
    echo "--- the raw report ---"
    printf '%s\n' "$REPORT" | head -40
  fi

  # THE GATE MUST HAVE MEASURED SOMETHING.
  #
  # An empty report PASSED the first version of this script. That is
  # the worst way for a gate to fail: it tells you the site is
  # verified when nothing was verified at all. The report must
  # contain the scores, or the gate FAILS.
  if ! printf '%s\n' "$REPORT" | grep -q "^- Accessibility:"; then
    echo "FAIL  $site: Lighthouse produced no scores - nothing was measured."
    printf '%s\n' "$REPORT" | head -6 | sed 's/^/   /'
    FAILURES=$((FAILURES + 1))
    continue
  fi
  # The failing audits.
  # The audit names come from lines like "  - heading-order [accessibility]".
  # The set passed to tr must not START with a dash, or tr reads it as
  # an option - which is what the first version did, and it printed a
  # usage message on every site.
  # The failing audits are listed as:
  #
  #   - heading-order [accessibility]: Heading elements are not in a ...
  #
  # The name is between the "- " and the " [". The match is anchored to
  # the start of the line so a PROSE line cannot be mistaken for an
  # audit - and the leading whitespace is stripped first, because the
  # report indents the list.
  FAILED="$(printf '%s\n' "$REPORT" \
    | sed 's/^[[:space:]]*//' \
    | grep -E '^- [a-z0-9-]+ \[' \
    | sed -E 's/^- ([a-z0-9-]+) \[.*/\1/' \
    | sort -u)"
  # The scores, for the record.
  printf '%s\n' "$REPORT" | grep -E '^- (Accessibility|Best Practices|SEO)' | sed 's/^/   /'
  BAD=""
  for audit in $REQUIRED_AUDITS; do
    if printf '%s\n' "$FAILED" | grep -qx "$audit"; then
      BAD="$BAD $audit"
    fi
  done
  if [ -n "$BAD" ]; then
    echo "FAIL  $site: the required audits failed:$BAD"
    printf '%s\n' "$REPORT" | grep -A4 -E "^- ($BAD |$BAD)" | sed 's/^/   /' | head -20
    FAILURES=$((FAILURES + 1))
  else
    echo "PASS  $site: every required audit passes"
  fi
done

"$CD" stop >/dev/null 2>&1

echo ""
echo "===================================================================="
if [ "$FAILURES" -gt 0 ]; then
  echo "[FAIL] lighthouse gate  $FAILURES site(s) failed a required audit"
  echo "===================================================================="
  exit 1
fi
echo "[PASS] lighthouse gate  every required audit passes on all four sites"
echo "===================================================================="
exit 0

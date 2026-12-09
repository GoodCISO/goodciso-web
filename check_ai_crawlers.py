#!/usr/bin/env python3
"""Prove that the AI crawlers which matter can actually fetch our sites.

WHAT THIS IS, AND WHY IT IS NOT A ROUTINE CHECK

We publish an `llms.txt` on every site, and our `robots.txt` declares
every AI-crawler token by hand. Neither of those proves a crawler can
REACH the site. A CDN can block a crawler while `robots.txt` says
nothing about it - that is the "challenge" case, and it is invisible
from the HTML.

So this fetches every site with each crawler's REAL user agent and
checks the answer. It is the lift from `wespreadjam/openaeo`, whose
`site_check.py` does the same thing and is worth reading for the
taxonomy it uses.

THE CRAWLER TAXONOMY MATTERS, AND IT IS THE POINT

  search     the token fetches pages when an engine ANSWERS, so
             blocking it removes the site from answers
  training   the token affects training only
  grounding  Google-Extended: not a crawler of its own, but it controls
             whether Gemini apps and Vertex AI grounding may use the
             site

Our `robots.txt` groups its tokens by what they do. This proves the
grouping works.

THE CAVEAT, STATED RATHER THAN HIDDEN

The test sends each crawler's user agent from THIS machine's IP
address. A CDN verifies real bots by their IP, so it can block the
test while letting the real one in (common for Googlebot and Bingbot),
or let the test in while blocking the real one. **This is evidence,
not proof.** A failure must be confirmed in the CDN's bot settings or
the server logs before anything is changed.

Run: python3.12 check_ai_crawlers.py [--live]
"""
from __future__ import annotations

import sys
import urllib.error
import urllib.request

# The crawlers, and what each one DOES.
#
# The user agents are the crawlers' own published strings - they are
# what identifies the crawler to a CDN, so the test has to use them
# exactly.
CRAWLERS = {
    # --- search: these fetch pages when an engine answers -------------
    "OAI-SearchBot": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot",
    ),
    "ChatGPT-User": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; ChatGPT-User/1.0; +https://openai.com/bot",
    ),
    "PerplexityBot": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot",
    ),
    "Perplexity-User": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user",
    ),
    "Claude-SearchBot": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; Claude-SearchBot/1.0; +https://claude.ai/bot",
    ),
    "Claude-User": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; Claude-User/1.0; +https://claude.ai/bot",
    ),
    "Googlebot": (
        "search",
        "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    ),
    "Bingbot": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm "
        "Chrome/116.0.1938.76 Safari/537.36",
    ),
    "DuckAssistBot": (
        "search",
        "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)",
    ),
    "MistralAI-User": (
        "search",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; MistralAI-User/1.0; +https://docs.mistral.ai/robots",
    ),
    # --- training: these affect training only ---------------------------
    "GPTBot": (
        "training",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; GPTBot/1.1; +https://openai.com/gptbot",
    ),
    "ClaudeBot": (
        "training",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; ClaudeBot/1.0; +claudebot@anthropic.com",
    ),
    "Meta-ExternalAgent": (
        "training",
        "meta-externalagent/1.1 "
        "(+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
    ),
    "Amazonbot": (
        "training",
        "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); "
        "compatible; Amazonbot/0.1; "
        "+https://developer.amazon.com/support/amazonbot "
        "Chrome/119.0.6045.214 Safari/537.36",
    ),
    # --- grounding ------------------------------------------------------
    "Google-Extended": (
        "grounding",
        "Mozilla/5.0 (compatible; Google-Extended)",
    ),
}

# The sites, and the paths that must be reachable. "/" is the homepage;
# "/llms.txt" is the machine-readable entry point every one of these
# crawlers is most likely to fetch first.
SITES = {
    "goodciso.org": "https://goodciso.org",
    "aware.goodciso.org": "https://aware.goodciso.org",
    "docs.aware.goodciso.org": "https://docs.aware.goodciso.org",
    "demo.aware.goodciso.org": "https://demo.aware.goodciso.org",
}

PATHS = ("/", "/llms.txt", "/robots.txt")


def fetch(url: str, ua: str) -> tuple[int, bool]:
    """The status, and whether it looks like a challenge."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": ua,
            "Accept": "text/html,application/xhtml+xml,text/plain,*/*",
            "Accept-Language": "en-GB,en;q=0.9",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read(4096).lower()
            status = r.status
    except urllib.error.HTTPError as e:
        body = b""
        try:
            body = e.read(4096).lower()
        except Exception:
            pass
        status = e.code
    except Exception:
        return 0, False
    # A challenge: a 403/503 with a captcha or a "checking your
    # browser" page. That is the case robots.txt cannot express.
    challenged = status in (403, 503) and (
        b"captcha" in body
        or b"checking your browser" in body
        or b"cf-browser-verification" in body
        or b"just a moment" in body
    )
    return status, challenged


def main() -> int:
    live = "--live" in sys.argv
    if not live:
        print(
            "This check fetches the PRODUCTION sites with each crawler's own "
            "user agent.\n"
            "It is read-only, but it does make outbound requests, so it runs "
            "only on demand:\n"
            "    python3.12 check_ai_crawlers.py --live"
        )
        return 0

    failures = 0
    print("AI-crawler reachability")
    print("=" * 74)
    print(
        "NOTE: this sends each crawler's user agent from THIS machine's IP. "
        "A CDN\nverifies real bots by their IP, so a failure here must be "
        "confirmed in the\nCDN's bot settings or the server logs before "
        "anything is changed."
    )
    print()

    for host, base in SITES.items():
        print(f"{host}")
        for name, (kind, ua) in CRAWLERS.items():
            for path in PATHS:
                status, challenged = fetch(base + path, ua)
                if status != 200:
                    failures += 1
                    note = " CHALLENGED" if challenged else ""
                    print(
                        f"   FAIL  {name:20} ({kind:9}) {path:12} -> {status}{note}"
                    )
        # One line per crawler would be noisy; the summary is per site.
        ok = all(
            fetch(base + p, ua)[0] == 200
            for _, (_, ua) in CRAWLERS.items()
            for p in PATHS
        )
        print(f"   {'PASS' if ok else 'FAIL'}: every crawler reaches every path")
        print()

    print("=" * 74)
    if failures:
        print(f"[FAIL] ai crawlers  {failures} fetch(es) did not answer 200")
        print("=" * 74)
        return 1
    print("[PASS] ai crawlers  every crawler reaches every path on every site")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    sys.exit(main())

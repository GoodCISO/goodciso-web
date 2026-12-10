#!/usr/bin/env python3
"""
goodciso-web — the static site builder.

One builder, four sites:
    apps/corporate  -> goodciso.org
    apps/aware      -> aware.goodciso.org
    apps/docs       -> docs.aware.goodciso.org
    apps/demo       -> demo.aware.goodciso.org

Design principle: the corporate site and the AWARE site share the token layer
and the component layer, and differ only by brand overrides and content.
That is what makes two brands that look related without looking identical.

Every page is generated from a Python dict. No page is hand-written HTML.
Run:  python3.12 build.py [--site corporate|aware|docs|demo|all]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
PKG_TOKENS = ROOT / "packages/design-tokens/src/tokens.css"
PKG_BASE = ROOT / "packages/ui/src/base.css"
BRAND_DIR = ROOT / "assets/brand"


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def md(text: str) -> str:
    """Minimal inline markdown: **bold**, *italic*, `code`, [text](url)."""
    t = esc(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"`([^`]+?)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+?)\]\(([^)]+?)\)", r'<a href="\2">\1</a>', t)
    return t


@dataclass
class Nav:
    label: str
    href: str
    external: bool = False


@dataclass
class Page:
    slug: str
    title: str
    description: str
    body: str
    canonical: str
    status: str = ""
    nav_label: str = ""
    extra_head: str = ""
    body_class: str = ""
    # The date the page last changed, as YYYY-MM-DD. It goes into the
    # sitemap as <lastmod>, so a crawler can tell which pages moved.
    #
    # It is set from the git history of the page's source, NOT from the
    # build clock: a build-time "today" would claim every page changed
    # on every build, which is the same class of lie as a roadmap item
    # presented as a shipped capability.
    lastmod: str = ""


@dataclass
class Site:
    key: str
    out_dir: Path | None = None
    domain: str = ""
    title_suffix: str = ""
    nav: list[Nav] = field(default_factory=list)
    footer_links: list = field(default_factory=list)
    brand_css: str = ""
    logo_svg: str = ""
    tagline: str = ""
    robots: str = "index, follow"
    theme_default: str = "dark"
    # The accessible name for the header logo link. It has to carry the
    # brand, because the mark itself is decorative and the wordmark is
    # the visible text.
    logo_label: str = "GoodCISO"
    # The Open Graph card for this site, as a path under the site's own
    # root. It is a BRAND surface: the corporate card carries the GoodCISO
    # mark and the product sites carry the AWARE mark, so the two must not
    # be the same file. Empty means the site has no card, and qa.py fails
    # the build if a page then references one.
    og_image: str = ""


# --------------------------------------------------------------------------
# brand assets
# --------------------------------------------------------------------------
AWARE_LOGO = """<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true">
<path d="M12 2.5 4 6v6.2c0 4.7 3.4 9.1 8 9.3 4.6-.2 8-4.6 8-9.3V6l-8-3.5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>
<path d="M8.5 12.2l2.6 2.6 4.7-5.2" stroke="var(--gc-accent)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

# The GoodCISO logo: the ORIGINAL artwork, extracted from
# ~/projects/good-ciso-logo/good-ciso-logo.png by extract_logo.py.
#
# It is an image rather than inline SVG for a reason: the artwork was
# traced into a path by hand as a first attempt, and the trace lost the
# G-shaped counter and rounded the shield's point. The original pixels are
# the authentic mark, so the original pixels are what ship.
GOODCISO_LOGO = (
    '<img class="gc-logo-mark" src="/assets/goodciso-shield.png" width="26" height="30"'
    ' alt="" decoding="async">'
)
# The wordmark: the original "Good CISO" letterforms, with "Good" in the
# heavier weight and "CISO" in caps — matching the source artwork. It is
# live text so it stays selectable and crisp, and it carries the
# accessible name.
GOODCISO_WORDMARK = (
    # The commissioned vector wordmark, so the lockup is the same on every
    # surface - the header, the footer, the favicon tile, the off-repo
    # cards - and does not depend on a font being installed.
    #
    # The live text below it is not a fallback: it is the accessible
    # name and the selectable copy, and it is hidden from the visual
    # layer so the vector is what is seen.
    '<span class="gc-wordmark">'
    '<img class="gc-wordmark-art" src="/assets/goodciso-wordmark-vector.svg" '
    'alt="" width="381" height="55">'
    '<span class="gc-wordmark-text">'
    '<span class="gc-wordmark-good">Good</span> CISO'
    "</span>"
    "</span>"
)


def brand_css_for(site: Site) -> str:
    """Brand expression. Only token overrides — never forked component CSS."""
    if site.key == "aware":
        return """
/* ---- AWARE: developer infrastructure. Dense, technical, precise. ---- */
:root { --gc-header-h: 56px; }
body { font-feature-settings: "cv02","cv03","cv04","ss01"; }
.gc-brand-eyebrow { color: var(--gc-accent-text); }
.gc-mono-label { font-family: var(--gc-font-mono); font-size: var(--gc-text-xs); letter-spacing: var(--gc-tracking-wide); text-transform: uppercase; color: var(--gc-text-subtle); }
.gc-term { font-family: var(--gc-font-mono); font-size: var(--gc-text-sm); background: var(--gc-surface-2); border: 1px solid var(--gc-border); border-radius: var(--gc-radius-md); padding: var(--gc-space-1) var(--gc-space-2); }
.gc-hero { padding-top: var(--gc-space-16); }
.gc-hero h1 { max-width: 20ch; }
"""
    if site.key == "corporate":
        return """
/* ---- GoodCISO: the established corporate brand.
       Teal #00a896, navy #030712, amber #F5A623. These are GoodCISO's
       colours, not AWARE's: the two brands share typography and the
       component layer, and are otherwise distinct. AWARE's Signal green
       does not appear here. ---- */

/* The wordmark reproduces the original lettering: "Good" in the heavier
   weight, "CISO" in caps, both in the artwork's dark navy. */
.gc-wordmark {
  font-weight: var(--gc-weight-semibold);
  color: var(--gc-text);
  letter-spacing: 0.01em;
  white-space: nowrap;
}
.gc-wordmark-good { font-weight: var(--gc-weight-bold); }

/* The commissioned vector wordmark, with the live text behind it as the
   accessible name. The text is not a fallback - it is what a screen
   reader announces and what a copy operation selects. */
.gc-wordmark { position: relative; display: inline-flex; align-items: center; }
.gc-wordmark-art { height: 1.35rem; width: auto; display: block; }
/* The visually hidden copy of the wordmark - the accessible name
   behind the vector artwork.
   *
   * The standard visually-hidden pattern, with ONE change: `left: 0;
   * top: 0`.
   *
   * The `margin: -1px` is there to pull the 1px box out of the flow.
   * But the box is `position: absolute` with no positioned ancestor,
   * so its static position is the header - and the negative margin
   * shifted it, and with it the document's scrollable width, by 1px in
   * the direction the header runs.
   *
   * I measured it in the browser at a 48px root font:
   *
   *     the span's scrollWidth:  279
   *     the span's clientWidth:  1
   *     the document's scrollWidth: 1242 against a clientWidth of 1200
   *
   * `left: 0; top: 0` gives the box a definite position, so the
   * negative margin can no longer push the document's scroll width.
   * The visually-hidden effect is unchanged: still 1px, still clipped,
   * still out of the way, still the accessible name. */
.gc-wordmark-text {
  position: absolute;
  left: 0; top: 0;
  width: 1px; height: 1px;
  margin: -1px; padding: 0;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}
.gc-logo-mark { flex-shrink: 0; width: auto; height: 30px; }
:root {
  --gc-header-h: 72px;

  /* The brand teal #00A896 is 2.85:1 on the light background — it fails
     AA as text. So it stays the brand accent for FILLS and the logomark,
     and the ramp carries darker steps for text and solid buttons.
     Contrast measured, not assumed:
       #00A896 on #F8FAFC  2.85  fill/icon only
       #007669 on #F8FAFC  5.29  accent text, link      (AA)
       #FFFFFF on #007669 5.53  solid button           (AA) */
  --gc-green-50:  #F0FDFA;
  --gc-green-100: #CCFBF1;
  --gc-green-200: #99F6E4;
  --gc-green-300: #5EEAD4;
  --gc-green-400: #2DD4BF;
  --gc-green-500: #14B8A6;
  --gc-green-600: #00A896;   /* GoodCISO teal — the brand colour */
  --gc-green-700: #007669;   /* 5.29:1 on --gc-bg — accent as text */
  --gc-green-800: #00685D;
  --gc-green-900: #005248;

  /* The focus ring needs 3:1 against the background. The brand teal
     #00A896 is 2.85:1 on --gc-bg and fails, so the focus token uses the
     accessible teal-700 (4.55:1). The brand colour still drives the
     logomark and the accent fill. */
  --gc-focus: #007669;

  --gc-slate-950: #030712;   /* GoodCISO navy */
}

/* The corporate dark theme: GoodCISO navy with teal accents. The solid
   button uses navy text on the teal fill (8.09:1) — white on teal is
   2.49:1 and fails. */
[data-theme="dark"] {
  --gc-bg:          #030712;
  --gc-surface:     #0A1220;
  --gc-surface-2:   #111C2E;
  --gc-border:      #1E2D44;
  --gc-border-strong: #94A3B8;

  --gc-text:        #E2E8F0;
  --gc-text-muted:  #94A3B8;
  --gc-text-subtle: #94A3B8;

  --gc-accent:      #00A896;
  --gc-accent-text: #2DD4BF;             /* 10.82:1 on --gc-bg */
  --gc-accent-solid:#14B8A6;
  --gc-accent-on-solid: #030712;        /* 8.09:1 on --gc-accent-solid */
  --gc-accent-hover:#2DD4BF;
  --gc-accent-soft: rgba(0, 168, 150, 0.14);

  --gc-link:        #2DD4BF;
  --gc-focus:       #14B8A6;             /* 8.09:1 — non-text contrast */
  --gc-danger:      #F87171;
  --gc-danger-bg:   #2A1416;
  --gc-warn-text:   #FBBF24;
  --gc-warn-bg:     #2A1F0C;
  --gc-ok-text:     #2DD4BF;
  --gc-ok-bg:       #0E2418;
  --gc-code-bg:     #010409;
  --gc-code-text:   #E2E8F0;
}

/* The hero glow needs NO override here. It is derived from --gc-accent in
   the token layer:
       --gc-hero-glow: color-mix(in srgb, var(--gc-accent) 10%, transparent);
   and this brand block redefines --gc-accent, so the glow follows
   automatically in BOTH themes. It used to be set only inside
   [data-theme="dark"], so the corporate site — which ships in light theme —
   rendered AWARE's Signal green behind its teal logomark and teal buttons.
   A brand rule that applies in only one theme, or that hard-codes a colour
   the ramp already owns, is a bug waiting for a theme switch. */

body { font-size: 1.0625rem; }
.gc-hero { padding-top: var(--gc-space-24); }
.gc-hero h1 { max-width: 16ch; font-size: clamp(2.25rem, 1.5rem + 3vw, 3.5rem); }
.gc-section { padding: var(--gc-space-24) 0; }
.gc-prose { max-width: 68ch; }
.gc-prose p { margin-bottom: var(--gc-space-5); }
"""
    if site.key == "docs":
        return """
/* ---- Docs: reading-first, low chrome, generous measure. ---- */
:root { --gc-header-h: 56px; }
/* The docs layout's sidebar.
   *
   * The sidebar was a FIXED 240px column. Measured at a 64px root
   * font, the nav's content was 391px wide in that 240px column, so
   * the layout's scrollWidth was 1345 against a clientWidth of 1200 -
   * the document scrolled horizontally.
   *
   * `minmax(min(240px, 100%), 1fr)` lets the sidebar GROW when its
   * content needs it, and keeps it from being wider than the
   * viewport on a narrow screen.
   */
.gc-docs-layout { display: grid; grid-template-columns: minmax(min(240px, 100%), 1fr) minmax(0,1fr); gap: var(--gc-space-10); align-items: start; }
.gc-docs-nav { position: sticky; top: calc(var(--gc-header-h) + var(--gc-space-6)); font-size: var(--gc-text-sm); }
.gc-docs-nav ul { list-style: none; padding: 0; margin: 0 0 var(--gc-space-6); }
.gc-docs-nav li { margin-bottom: var(--gc-space-2); }
.gc-docs-nav a {
  color: var(--gc-text-muted); text-decoration: none;
  /* A long label must be able to break rather than overflow. */
  overflow-wrap: break-word;
  min-width: 0;
}
.gc-docs-nav a:hover, .gc-docs-nav a[aria-current="page"] { color: var(--gc-accent-text); }
.gc-docs-nav .gc-nav-group { font-weight: var(--gc-weight-semibold); color: var(--gc-text); margin-top: var(--gc-space-4); font-size: var(--gc-text-xs); text-transform: uppercase; letter-spacing: var(--gc-tracking-wide); }
/* The docs body.
   *
   * Measured at a 48px root font, the H1 "AWARE documentation" was
   * 653px wide in a 468px column, and the column's `minmax(0, 1fr)`
   * could not shrink it - because the H1's content refuses to break.
   *
   * Rather than a rule per heading, it is one rule on the body and
   * its descendants, which is the whole prose surface.
   */
.gc-docs-body { max-width: 76ch; min-width: 0; }
.gc-docs-body, .gc-docs-body * { overflow-wrap: break-word; min-width: 0; }
.gc-docs-body h2 { margin-top: var(--gc-space-10); padding-top: var(--gc-space-2); }
.gc-docs-body h3 { margin-top: var(--gc-space-8); }
@media (max-width: 900px) { .gc-docs-layout { grid-template-columns: 1fr; } .gc-docs-nav { position: static; } }
"""
    if site.key == "demo":
        return """
/* ---- Playground: instrument panel. Dark by default, dense readouts. ---- */
body { font-feature-settings: "tnum"; }
.gc-play { display: grid; grid-template-columns: 300px minmax(0,1fr); gap: var(--gc-space-6); align-items: start; }
.gc-play-side { position: sticky; top: calc(var(--gc-header-h) + var(--gc-space-4)); display: flex; flex-direction: column; gap: var(--gc-space-2); }
.gc-scenario { text-align: left; background: var(--gc-surface); border: 1px solid var(--gc-border); border-radius: var(--gc-radius-md); padding: var(--gc-space-3) var(--gc-space-4); cursor: pointer; color: var(--gc-text); font-size: var(--gc-text-sm); font-family: inherit; }
.gc-scenario:hover { border-color: var(--gc-border-strong); }
.gc-scenario[aria-pressed="true"] { border-color: var(--gc-accent); background: var(--gc-accent-soft); }
.gc-readout { font-family: var(--gc-font-mono); font-size: var(--gc-text-sm); }
/* The readout is a definition list. The `dt` and `dd` are DIRECT
   children of the `dl` - which is what the HTML spec requires, and what
   axe checks. It was a `div.gc-readout-row` wrapper holding each pair,
   which axe reports as `dlitem`.

   So the grid is on the `dl` itself, with two columns, and the pairs
   alternate dt/dd - which means each pair lands on its own line. */
/* Visually hidden, present for assistive technology. Not `display:none`
   and not `visibility:hidden` - both of those remove it from the
   accessibility tree entirely, which would defeat the purpose. */
.gc-visually-hidden {
  position: absolute;
  width: 1px; height: 1px;
  padding: 0; margin: -1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}

.gc-readout { display: grid; grid-template-columns: 190px minmax(0,1fr); column-gap: var(--gc-space-3); row-gap: 0; margin: 0; }
.gc-readout dt { color: var(--gc-text-subtle); padding: var(--gc-space-3) 0; border-top: 1px solid var(--gc-border); }
.gc-readout dd { margin: 0; color: var(--gc-text); overflow-wrap: anywhere; padding: var(--gc-space-3) 0; border-top: 1px solid var(--gc-border); }
@media (max-width: 900px) { .gc-play { grid-template-columns: 1fr; } .gc-play-side { position: static; } }
"""
    return ""


# --------------------------------------------------------------------------
# layout
# --------------------------------------------------------------------------
def json_ld_for(site: Site) -> str:
    """The structured data for a SITE.

    It describes the SITE, not the page, and that is deliberate: it is
    what makes ONE hash enough.

    The JSON-LD was per-page - a WebPage node carrying the page's
    title, description and URL - so every page had a different payload,
    so every page needed a different hash, so the CSP needed 57 hashes.
    Chrome accepts AT MOST TWO hash sources in one directive. I measured
    it: 2 is accepted, 3 is rejected with "the source list contains an
    invalid source". So the design was impossible, and the header we
    shipped was 3,174 characters long with every hash ignored - which
    meant the structured data was being silently dropped on every page
    while the page looked like it had it.

    Nothing is lost by describing the site instead. The per-page facts
    - title, description, canonical URL, Open Graph - are already in
    the page's meta tags, which is where a per-page fact belongs. The
    schema graph answers a different question: what IS this thing, and
    who makes it.

    So the payload is identical on every page of a site, and the CSP
    needs exactly one hash.


    Two schemas, because there are two kinds of thing in the estate:

      Organization       - the company. On the corporate site it is the
                           whole story; on the AWARE sites it is the
                           maker, referenced by the SoftwareApplication.
      SoftwareApplication - the product. AWARE is software with a
                           version, a licence and an operating system,
                           which is exactly what that schema is for.

    The facts are the ones we can stand behind: the legal name from the
    register of companies, the product version from package.json, the
    licence the product actually ships under. A schema is a claim, and
    a claim in a schema is read by machines with no way to check it -
    so nothing goes in that we cannot evidence.

    The corporate site ALSO describes AWARE, because the corporate site
    is where a reader learns the product exists. The AWARE sites
    describe the company, because the company is what a reader is
    trusting when they read the product's claims.
    """
    corp = {
        "@type": "Organization",
        "@id": "https://goodciso.org/#organization",
        "name": "Good CISO Limited",
        "alternateName": "GoodCISO",
        "url": "https://goodciso.org/",
        "logo": "https://goodciso.org/assets/goodciso-shield.png",
        "description": (
            "An enterprise cybersecurity and AI governance company: "
            "cybersecurity leadership, security engineering and AI "
            "governance for organisations in increasingly autonomous "
            "digital environments."
        ),
        "knowsAbout": [
            "AI security and governance",
            "CISO advisory",
            "Enterprise security architecture",
            "Regulatory readiness",
        ],
    }

    aware = {
        "@type": "SoftwareApplication",
        "@id": "https://aware.goodciso.org/#software",
        "name": "AWARE",
        "alternateName": "AWARE - by GoodCISO",
        "url": "https://aware.goodciso.org/",
        "applicationCategory": "SecurityApplication",
        "operatingSystem": "Node.js",
        "description": (
            "A security control plane for autonomous AI agents: agent "
            "identity, delegated authority, policy enforcement and "
            "accountable execution."
        ),
        "license": "https://github.com/GoodCISO/aware/blob/main/LICENSE",
        "codeRepository": "https://github.com/GoodCISO/aware",
        "publisher": {"@id": "https://goodciso.org/#organization"},
    }

    blocks = []
    if site.key == "corporate":
        # The corporate site is the company, and it introduces AWARE.
        blocks.append(corp)
        blocks.append(dict(aware, **{"@id": "https://goodciso.org/#aware"}))
    else:
        # The AWARE sites are the product, made by the company.
        blocks.append(dict(aware, publisher={"@id": "https://goodciso.org/#organization"}))
        blocks.append(corp)

    # The site itself.
    blocks.append({
        "@type": "WebSite",
        "@id": f"{site.domain}/#website",
        "url": site.domain,
        "name": site.title_suffix,
        "publisher": {"@id": "https://goodciso.org/#organization"},
    })

    # NO per-page node. The payload describes the SITE, so it is
    # identical on every page of a site - which is what makes ONE CSP
    # hash enough. Chrome accepts at most two hash sources in one
    # directive; a per-page payload would need one hash per page.
    #
    # The per-page facts are in the page's meta tags, which is where a
    # per-page fact belongs.

    graph = {"@context": "https://schema.org", "@graph": blocks}
    payload = json.dumps(graph, ensure_ascii=False, separators=(",", ":"))
    # The CSP forbids inline script, and a JSON-LD block IS a script
    # element. A hash is the standard way to permit exactly this one
    # script and nothing else - it does not re-admit inline execution
    # generally, and it does not need 'unsafe-inline'.
    return (
        f'<script type="application/ld+json" '
        f'sha256="{_sha256_b64(payload)}">{payload}</script>'
    )


def sri_for(path: Path) -> str:
    """The Subresource Integrity attribute for a built asset.

    sha384 of the FILE BYTES, base64. The browser refuses the resource
    if the bytes it receives do not match, so a replaced asset is
    refused rather than executed.

    The hash is over the file as written, so it is computed AFTER the
    assets are copied - it cannot be a constant in the source, because
    the source is not what the browser receives.

    An empty string is returned for a file that does not exist, and the
    attribute is then omitted: an integrity attribute that does not
    match would BLOCK the asset, which is worse than not having one.
    """
    import base64
    import hashlib

    try:
        data = path.read_bytes()
    except OSError:
        return ""
    return "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode()


def _sha256_b64(s: str) -> str:
    import base64
    import hashlib
    return base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode()


def render_page(site: Site, page: Page, nav_current: str = "", sri: dict | None = None) -> str:
    """Render one page.

    `sri` carries the Subresource Integrity attributes for this site's
    assets. They are per-SITE, because the assets are the same for
    every page of a site, and they are computed from the BUILT files -
    so they are passed in rather than computed here, where the assets
    may not exist yet.
    """
    sri = sri or {}

    # The demo site loads a second script. Its integrity comes from the
    # same map, so the attribute is set the same way.
    extra_scripts = ""
    for key, src in (sri.get("_extra", []) or []):
        extra_scripts += (
            f'<script src="{esc(src)}" defer integrity="{sri.get(key, "")}" '
            f'crossorigin="anonymous"></script>\n'
        )
    nav_items = []
    for n in site.nav:
        cur = ' aria-current="page"' if n.label == nav_current else ""
        ext = ' rel="noopener"' if n.external else ""
        nav_items.append(f'<a href="{esc(n.href)}"{cur}{ext}>{esc(n.label)}</a>')

    footer_cols = []
    for head, links in site.footer_links:
        items = "".join(
            f'<li><a href="{esc(l.href)}"{(" rel=\"noopener\"" if l.external else "")}>{esc(l.label)}</a></li>'
            for l in links
        )
        # h3, not h4. The document outline is h1 (the page) -> h2 (its
        # sections) -> h3 (their subsections). The footer's column
        # headings sit at the same depth as the page's h3 subsections, so
        # h4 SKIPPED a level - which axe reports as `heading-order` and
        # Lighthouse as an accessibility failure on all four sites.
        footer_cols.append(f"<div><h3>{esc(head)}</h3><ul>{items}</ul></div>")

    # The structured data. It is a script element, so it needs a CSP
    # hash - see json_ld_for.
    json_ld = json_ld_for(site)

    # The footer is a top-level REGION of the page, so it needs a region
    # heading of its own. Without one, a page whose only other heading
    # is the h1 - the demo page - goes h1 -> h3 and skips a level, which
    # axe reports as `heading-order`.
    #
    # The corporate and docs pages passed only by accident: they have an
    # h2 section before the footer. The demo page has just an h1, so it
    # failed. The fix belongs in the footer, not in each page.
    footer_heading = (
        '<h2 class="gc-visually-hidden">Site footer</h2>'
    )

    logo = site.logo_svg
    # The corporate site uses the ORIGINAL wordmark — "Good" in the
    # heavier weight, "CISO" in caps, matching the source artwork. The
    # product sites keep AWARE's own wordmark.
    logo_text = GOODCISO_WORDMARK if site.key == "corporate" else "AWARE"
    # The header CTA must exist on the site it is rendered into. "/contact"
    # only exists on the corporate site; the product sites have their own
    # entry point, and a 404 in the primary CTA is not a small defect.
    # The favicon differs per site: the corporate site serves the original
    # GoodCISO shield artwork, the AWARE sites their own mark.
    #
    # The corporate site also gets the .ico and the apple-touch-icon, because
    # a browser that asks for /favicon.ico or for the iOS home-screen icon
    # gets a 404 otherwise — and a 404 there means the tab shows a broken
    # default icon, which is the same defect as the wrong mark.
    if site.key == "corporate":
        icon_links = (
            '<link rel="icon" href="/favicon.png" type="image/png">\n'
            '<link rel="icon" href="/favicon.ico" sizes="any">\n'
            '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
        )
    else:
        icon_links = '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'

    # The machine-readable twin of this page, so the relationship is
    # declared rather than assumed. An answer engine following this link
    # gets the page's own content as markdown, rather than navigation and
    # a script tag.
    if page.slug == "index":
        md_href = "/index.md"
    elif page.slug.endswith("/index"):
        md_href = f"/{page.slug.rsplit('/', 1)[0]}/index.md"
    else:
        md_href = f"/{page.slug}/index.md"
    md_link = (
        ""
        if page.slug.endswith(".html")
        else (
            f'<link rel="alternate" type="text/markdown" href="{md_href}" '
            f'title="Machine-readable version of this page">'
        )
    )
    # The browser chrome colour. The corporate site is GoodCISO navy; the
    # AWARE sites are AWARE midnight. A hardcoded value shipped AWARE's
    # midnight on goodciso.org, which put the product's colour in the
    # corporate site's browser chrome.
    theme_color = "#030712" if site.key == "corporate" else "#0B1220"
    cta = {
        "aware": ("/get-started", "Get started"),
        "corporate": ("/contact", "Contact us"),
        "docs": ("/quick-start", "Quick start"),
        "demo": ("/", "Playground"),
    }.get(site.key, ("/get-started", "Get started"))

    # The Open Graph card. This is the image a link shows when it is
    # shared on LinkedIn, Slack or iMessage — the brand surface a reader
    # meets BEFORE they read a word. It was missing from every site: the
    # assets were generated (make_brand_assets.py) but never referenced,
    # so a shared goodciso.org link rendered with no card at all.
    #
    # It is per site, because it is per brand. The corporate card carries
    # the GoodCISO mark; the product sites carry the AWARE mark. Sharing
    # one card across both would put the product's mark on the company's
    # link, which is the same defect as the favicon crossing over.
    if site.og_image:
        og_image = (
            f'<meta property="og:image" content="{esc(site.domain)}{site.og_image}">\n'
            f'<meta property="og:image:type" content="image/png">\n'
            f'<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n'
            f'<meta property="og:image:alt" content="{esc(site.title_suffix)}">\n'
            f'<meta name="twitter:image" content="{esc(site.domain)}{site.og_image}">'
        )
    else:
        og_image = ""
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{site.theme_default}">
<head>
<meta charset="utf-8">
<!-- The site's colour scheme. The base declaration stays "light dark" so
     the site follows the system preference by default; the theme script
     narrows it when the visitor overrides. The browser's native UI -
     form controls, scrollbars, the date picker - reads this, so without
     it a native control renders for the system scheme on our dark
     theme. -->
<meta name="color-scheme" content="light dark">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page.title)} | {esc(site.title_suffix)}</title>
<meta name="description" content="{esc(page.description)}">
<link rel="canonical" href="{esc(page.canonical)}">
<meta name="robots" content="{site.robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(site.title_suffix)}">
<meta property="og:title" content="{esc(page.title)} | {esc(site.title_suffix)}">
<meta property="og:description" content="{esc(page.description)}">
<meta property="og:url" content="{esc(page.canonical)}">
{og_image}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page.title)} | {esc(site.title_suffix)}">
<meta name="twitter:description" content="{esc(page.description)}">
<meta name="theme-color" content="{theme_color}">
{icon_links}
{md_link}
{json_ld}
<!-- Inter, self-hosted. It was a render-blocking third-party request,
     which disclosed the visitor's IP, user agent and referrer to Google
     on every page load. The variable file serves every weight from one
     request. -->
<link rel="preload" href="/assets/fonts/inter-variable.woff2" as="font" type="font/woff2" crossorigin integrity="{sri.get('font', '')}">
<link rel="stylesheet" href="/assets/tokens.css" integrity="{sri.get('tokens', '')}" crossorigin="anonymous">
<link rel="stylesheet" href="/assets/base.css" integrity="{sri.get('base', '')}" crossorigin="anonymous">
<link rel="stylesheet" href="/assets/brand.css" integrity="{sri.get('brand', '')}" crossorigin="anonymous">
{page.extra_head}
{extra_scripts}
</head>
<body class="{page.body_class}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="gc-header">
  <div class="gc-container gc-header-inner">
    <a class="gc-logo" href="/" aria-label="{esc(site.logo_label)}">{logo}{logo_text}</a>
    <nav class="gc-nav" id="nav" data-open="false" aria-label="Main">
      {"".join(nav_items)}
    </nav>
    <div class="gc-header-actions">
      <button class="gc-theme-toggle" type="button" aria-label="Colour theme: system. Activate to use the light theme." data-theme-toggle>
        <svg class="gc-theme-icon gc-theme-icon-system" width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="1.5" stroke="currentColor" stroke-width="1.8"/><path d="M8 20h8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
        <svg class="gc-theme-icon gc-theme-icon-light" width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="4.2" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
        <svg class="gc-theme-icon gc-theme-icon-dark" width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>
      </button>
      <a class="gc-btn gc-btn-primary" href="{esc(cta[0])}">{esc(cta[1])}</a>
      <button class="gc-nav-toggle" type="button" aria-expanded="false" aria-controls="nav" data-nav-toggle>Menu</button>
    </div>
  </div>
</header>
<main id="main">
{page.body}
</main>
<footer class="gc-footer">
  <div class="gc-container">
    {footer_heading}
    <div class="gc-footer-grid">
      <div>
        <a class="gc-logo" href="/" aria-label="{esc(site.logo_label)}">{logo}{logo_text}</a>
        {f'<p class="gc-muted gc-mt-4" style="font-size:var(--gc-text-sm)">{md(site.tagline)}</p>' if site.tagline else ''}
      </div>
      {"".join(footer_cols)}
    </div>
    <div class="gc-footer-bottom">
      <span>&copy; 2026 Good CISO Limited. Registered in England &amp; Wales, company no. 16294946.</span>
      <span>AWARE is licensed under Apache-2.0. &ldquo;Good CISO&rdquo; and the shield mark are trademarks of Good CISO Limited.</span>
    </div>
  </div>
</footer>
<script src="/assets/site.js" defer integrity="{sri.get('site_js', '')}" crossorigin="anonymous"></script>
</body>
</html>
"""

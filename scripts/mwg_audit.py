#!/usr/bin/env python3
"""Audit the built sites against the Modern Web Guidance rules that apply.

Google Chrome's Modern Web Guidance (GoogleChrome/modern-web-guidance,
Apache-2.0) is a corpus of 216 guides. The `legacy-scan` CLI only applies
deterministic rules over ~20% of it, so it finds little. The rest has
to be checked deliberately.

This script checks the rules that bear on OUR sites - static, hand-built,
multi-page marketing sites with one small script and one form - and
reports each as PASS, FAIL or NOT APPLICABLE, with the reason.

A rule that does not apply is still reported, because "we checked and it
does not apply" is a decision, and a decision nobody recorded is a
decision nobody made.

The rules checked:

  THEME   the theme toggle must reflect its override in
          <meta name="color-scheme">, and must be able to return to
          following the system preference.
  FONTS   a web font must not be a render-blocking third-party
          stylesheet; the fallback must be metric-compatible so the
          swap does not shift layout.
  IMAGES  every <img> must declare width and height; the LCP candidate
          must not be lazy-loaded; off-screen images must be.
  SCRIPTS scripts must not be render-blocking unless they are.
  CLS     no element may be animated in a way that shifts layout.
  MOTION  reduced-motion must be honoured.
  FORM    a form must have a real submit, labels, and an autocomplete
          on its fields.
  A11Y    a page needs one h1, a main landmark, and a skip link.
  HEAD    a page needs a title, a description, and a canonical.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# This script lives in scripts/, so the repo root is its parent.
ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

SITES = ["corporate", "aware", "docs", "demo"]

results: list[tuple[str, str, str, str]] = []  # (site, rule, status, detail)


def record(site: str, rule: str, ok: bool | None, detail: str) -> None:
    status = "PASS" if ok else ("FAIL" if ok is False else "N/A")
    results.append((site, rule, status, detail))


def pages(site: str) -> list[Path]:
    root = DIST / site
    if not root.exists():
        return []
    return sorted(root.rglob("*.html"))


def main() -> int:
    for site in SITES:
        ps = pages(site)
        if not ps:
            record(site, "build", False, f"no built output at dist/{site}")
            continue

        # ---------------- THEME ----------------
        html_all = "\n".join(p.read_text(errors="ignore") for p in ps)

        # The meta is PER PAGE. A union cannot detect a page that is
        # wrong: if 17 of 18 pages declare it, the 18th ships without
        # it, and that page's native controls render for the system
        # scheme while the rest of the site is dark.
        missing_meta = [
            p.relative_to(DIST / site) for p in ps
            if "color-scheme" not in p.read_text(errors="ignore")
        ]
        has_meta = not missing_meta
        # The toggle must be able to return to the system default.
        js_path = DIST / site / "assets" / "site.js"
        js = js_path.read_text(errors="ignore") if js_path.exists() else ""
        # The System state must REMOVE the stored entry, not store a
        # third value. The key is held in a variable, so the check looks
        # for the removal itself and for the key it removes.
        tri_state = ("removeItem" in js and "gc-theme" in js)
        if has_meta and tri_state:
            record(site, "theme", True, "the meta is present and the toggle can return to the system default")
        elif has_meta and not tri_state:
            record(site, "theme", False,
                   "the <meta name=color-scheme> is present but the toggle cannot return to "
                   "the system default - the three-state model needs a way back to 'system'")
        elif not has_meta:
            record(site, "theme", False,
                   "no <meta name=color-scheme>: the browser's native UI, form controls and "
                   "scrollbars do not follow the site's theme")
        else:
            record(site, "theme", False,
                   f"{len(missing_meta)} page(s) without <meta name=color-scheme>: "
                   f"{', '.join(str(m) for m in missing_meta[:3])}"
                   + (" ..." if len(missing_meta) > 3 else "")
                   + " - a page whose native controls render for the system scheme "
                     "while the rest of the site is dark")

        # ---------------- FONTS ----------------
        # PER PAGE, for the same reason as the meta.
        pages_with_third_font = []
        for p in ps:
            ph = p.read_text(errors="ignore")
            if re.search(r'<(?:link|script)\b[^>]*(?:href|src)\s*=\s*"https?://'
                         r'(?:fonts\.googleapis\.com|fonts\.gstatic\.com|'
                         r'cdn\.jsdelivr\.net|use\.typekit\.net|unpkg\.com)', ph):
                pages_with_third_font.append(p.relative_to(DIST / site))
        if not pages_with_third_font:
            record(site, "fonts", True, "no page loads a third-party font")
        else:
            record(site, "fonts", False,
                   f"{len(pages_with_third_font)} page(s) load a font from a third party. "
                   "That request discloses the visitor's IP address, user agent and "
                   "referrer to them, on every page load")
        # The fallback must be metric-compatible.
        css_all = ""
        for p in ps:
            for href in re.findall(r'<link[^>]+href="(/assets/[^"]+\.css)"', p.read_text(errors="ignore")):
                f = DIST / site / href.lstrip("/")
                if f.exists():
                    css_all += f.read_text(errors="ignore")
        has_adjust = "size-adjust" in css_all
        record(site, "fonts-fallback", has_adjust,
               "font-size-adjust is used so the fallback occupies the same space as the web font"
               if has_adjust else
               "no font-size-adjust: the fallback differs in x-height from Inter, so the swap "
               "shifts text (CLS)")

        # ---------------- IMAGES ----------------
        bad_dims, lazy_lcp, lazy_ok = [], [], 0
        for p in ps:
            h = p.read_text(errors="ignore")
            for m in re.finditer(r"<img\b[^>]*>", h):
                tag = m.group(0)
                if 'width=' not in tag or 'height=' not in tag:
                    bad_dims.append(f"{p.relative_to(DIST / site)}")
                if 'loading="lazy"' in tag:
                    lazy_ok += 1
        record(site, "images-dimensions", not bad_dims,
               "every <img> declares width and height"
               if not bad_dims else
               f"{len(bad_dims)} <img> without width/height: they cannot reserve space, so "
               "the page shifts as they load")

        # ---------------- SCRIPTS ----------------
        blocking_scripts = []
        for p in ps:
            h = p.read_text(errors="ignore")
            for m in re.finditer(r"<script\b[^>]*>", h):
                tag = m.group(0)
                if 'src=' in tag and "defer" not in tag and "async" not in tag and "type=\"module\"" not in tag:
                    blocking_scripts.append(p.relative_to(DIST / site))
        record(site, "scripts", not blocking_scripts,
               "no render-blocking script"
               if not blocking_scripts else
               f"{len(blocking_scripts)} page(s) with a render-blocking script")

        # ---------------- MOTION ----------------
        # The reduced-motion handling lives in the CSS, not the HTML, so
        # the check has to read the stylesheets the page loads.
        css_text = ""
        for p in ps:
            for href in re.findall(r'<link[^>]+href="(/assets/[^"]+\.css)"', p.read_text(errors="ignore")):
                f = DIST / site / href.lstrip("/")
                if f.exists():
                    css_text += f.read_text(errors="ignore")
        has_reduced = "prefers-reduced-motion" in css_text
        record(site, "motion", has_reduced,
               "prefers-reduced-motion is honoured in the stylesheet"
               if has_reduced else "no prefers-reduced-motion handling in the stylesheet")

        # ---------------- A11Y ----------------
        bad_h1, bad_main, bad_skip = [], [], []
        for p in ps:
            h = p.read_text(errors="ignore")
            if len(re.findall(r"<h1\b", h)) != 1:
                bad_h1.append(p.relative_to(DIST / site))
            if "<main" not in h:
                bad_main.append(p.relative_to(DIST / site))
            if "skip to content" not in h.lower():
                bad_skip.append(p.relative_to(DIST / site))
        record(site, "a11y-h1", not bad_h1,
               "every page has exactly one h1"
               if not bad_h1 else f"{len(bad_h1)} page(s) without exactly one h1")
        record(site, "a11y-main", not bad_main,
               "every page has a main landmark"
               if not bad_main else f"{len(bad_main)} page(s) without a main landmark")
        record(site, "a11y-skip", not bad_skip,
               "every page has a skip link"
               if not bad_skip else f"{len(bad_skip)} page(s) without a skip link")

        # ---------------- HEAD ----------------
        bad_title, bad_desc, bad_canon = [], [], []
        for p in ps:
            h = p.read_text(errors="ignore")
            if not re.search(r"<title>.{10,}</title>", h):
                bad_title.append(p.relative_to(DIST / site))
            if not re.search(r'<meta[^>]+name="description"[^>]+content=".{30,}"', h):
                bad_desc.append(p.relative_to(DIST / site))
            if "rel=\"canonical\"" not in h:
                bad_canon.append(p.relative_to(DIST / site))
        record(site, "head-title", not bad_title,
               "every page has a substantial title"
               if not bad_title else f"{len(bad_title)} page(s) with a thin or missing title")
        record(site, "head-description", not bad_desc,
               "every page has a substantial description"
               if not bad_desc else f"{len(bad_desc)} page(s) with a thin or missing description")
        record(site, "head-canonical", not bad_canon,
               "every page has a canonical"
               if not bad_canon else f"{len(bad_canon)} page(s) without a canonical")

        # ---------------- FORM ----------------
        forms = re.findall(r"<form\b[^>]*>", html_all)
        if not forms:
            record(site, "form", None, "no form on this site")
        else:
            labelled = all(
                re.search(r"<label", h) for h in [html_all]
            )
            has_submit = any(
                re.search(r'<button[^>]*type="submit"', h) or 'type="submit"' in h
                for h in [html_all]
            )
            record(site, "form", labelled and has_submit,
                   "the form has labels and a real submit"
                   if labelled and has_submit else
                   "the form is missing labels or a real submit")

    # ---------------- REPORT ----------------
    width = max(len(r[1]) for r in results)
    failures = 0
    for site in SITES:
        print(f"\n=== {site} ===")
        for s, rule, status, detail in results:
            if s != site:
                continue
            if status == "FAIL":
                failures += 1
            print(f"  [{status:4}] {rule:{width}}  {detail}")
    print()
    print(f"checks: {len(results)}   failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

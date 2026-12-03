#!/usr/bin/env python3
"""
Builds RatioPack (ratios.meloza.app) static site, high-intent SEO/competitor pages,
GEO llms.txt, IndexNow key, sitemap.xml + standalone offline Pro ZIP deliverable.
"""
from datetime import date
import html
import json
import shutil
import zipfile
from pathlib import Path

from seo_pages import HOMEPAGE_FAQS, SEO_PAGES

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
ASSETS = ROOT / "assets"
DELIV_DIR = Path("/Users/zhanghucheng/Documents/盈利/deliverables/dist-first")
CONFIG_PATH = ROOT / "config.json"

DEFAULT_CFG = {
    "domain": "ratios.meloza.app",
    "creem_url": "https://www.creem.io/product/REPLACE_ME",
    "price_usd": 19,
    "has_demo_video": False,
    "indexnow_key": "7a4e9c2b5d8f1a6e3c0b9d4f2a7e8c1b",
}


def load_config():
    if CONFIG_PATH.exists():
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return {**DEFAULT_CFG, **cfg}
    CONFIG_PATH.write_text(json.dumps(DEFAULT_CFG, indent=2), encoding="utf-8")
    return DEFAULT_CFG


def build_jsonld(cfg, faqs, page_url, page_title, include_app=False):
    graph = []
    if include_app:
        graph.append(
            {
                "@type": "SoftwareApplication",
                "name": "RatioPack Pro",
                "applicationCategory": "DesignApplication",
                "operatingSystem": "Web Browser, macOS, Windows, Linux (100% Client-Side Offline HTML5)",
                "url": f"https://{cfg['domain']}/",
                "description": "1-click Etsy printable wall art resizer that converts 1 master artwork into all 5 print ratios (2:3, 3:4, 4:5, 11:14, ISO A1-A5) at verified 300 DPI under Etsy's 20MB file limit with zero cloud uploads.",
                "offers": {
                    "@type": "Offer",
                    "price": str(cfg["price_usd"]),
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": cfg["creem_url"],
                },
            }
        )
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "name": page_title,
                "url": page_url,
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faqs
                ],
            }
        )
    payload = {"@context": "https://schema.org", "@graph": graph}
    return f'<script type="application/ld+json">{json.dumps(payload, ensure_ascii=False)}</script>'


def render_faq_html(faqs, heading="Frequently Asked Questions"):
    items = "\n".join(
        f"""<details class="faq-item"{' open' if idx == 0 else ''}>
          <summary>{html.escape(q)}</summary>
          <p>{html.escape(a)}</p>
        </details>"""
        for idx, (q, a) in enumerate(faqs)
    )
    return f"""
    <section class="section" id="faq">
      <h2>{html.escape(heading)}</h2>
      <p class="sub">Everything Etsy digital download sellers ask before ditching monthly resizer subscriptions.</p>
      <div class="faq-list">{items}</div>
    </section>"""


def render_guides_hub_html(exclude_slug=None):
    cards = []
    for p in SEO_PAGES:
        if p["slug"] == exclude_slug:
            continue
        cards.append(
            f"""<a class="guide-card" href="./{p['slug']}.html">
              <strong>{html.escape(p['nav_label'])} →</strong>
              <span>{html.escape(p['meta_desc'])}</span>
            </a>"""
        )
    return f"""
    <section class="section" id="guides">
      <h2>Etsy Seller Sizing Guides &amp; No-Subscription Comparisons</h2>
      <p class="sub">Compare RatioPack against monthly cloud resizers and bookmark exact 300 DPI Etsy pixel charts.</p>
      <div class="guide-grid">{''.join(cards)}</div>
      <div class="sister-strip">
        <div><strong>More Zero-Subscription Indie Tools by Meloza:</strong> Keep 100% of your margins across taxes, payment fees &amp; dev workflows.</div>
        <div class="sister-links">
          <a href="https://ledger.meloza.app" target="_blank" rel="noopener">LocalLedger (Offline Bank PDF → CSV/QBO)</a>
          <a href="https://marginkit.meloza.app" target="_blank" rel="noopener">MarginKit (Payment Fee Calculators)</a>
          <a href="https://mcpkit.meloza.app" target="_blank" rel="noopener">MCPKit (AI Config Generators)</a>
          <a href="https://play.meloza.app" target="_blank" rel="noopener">Meloza Play (Daily Logic Puzzles)</a>
        </div>
      </div>
    </section>"""


def header_html(is_offline=False, is_subpage=False):
    if is_offline:
        nav = '<span class="brand-tag">OFFLINE PRO EDITION · UNLOCKED</span>'
    elif is_subpage:
        nav = (
            '<nav class="nav-links">'
            '<a href="./index.html?sample=1#tool">Live 5-Ratio Tool</a>'
            '<a href="./etsy-wall-art-size-chart-300-dpi-guide.html">300 DPI Size Chart</a>'
            '<a href="./snaptosize-alternative.html">vs SnapToSize</a>'
            '<a href="#pricing" class="cta-sm">Get Lifetime Pro ($19)</a>'
            "</nav>"
        )
    else:
        nav = (
            '<nav class="nav-links">'
            '<a href="#tool">Live Tool</a>'
            '<a href="./etsy-wall-art-size-chart-300-dpi-guide.html">300 DPI Chart</a>'
            '<a href="#faq">FAQ</a>'
            '<a href="#pricing" class="cta-sm">Get Lifetime Pro ($19)</a>'
            "</nav>"
        )
    return f"""
    <header class="site-hdr">
      <a class="brand" href="./index.html">Ratio<span>Pack</span> <span class="brand-tag">100% Local · 300 DPI</span></a>
      {nav}
    </header>"""


def analytics_tag() -> str:
    return (
        '<script data-meloza-analytics="ratios">'
        "(function(){try{if(location.protocol!=='https:'||navigator.webdriver||"
        "/bot|crawl|spider|slurp|headless|lighthouse|pagespeed|gtmetrix|pingdom|curl|wget|python/i.test(navigator.userAgent||''))return;"
        "var s='ratios',d=new Date(Date.now()+288e5).toISOString().slice(0,10).replace(/-/g,'_'),"
        "b='https://abacus.jasoncameron.dev/hit/meloza_analytics_9f4c2e8a/';"
        "fetch(b+'pv_'+s+'_'+d,{mode:'cors',keepalive:true}).catch(function(){});"
        "fetch(b+'tot_'+s,{mode:'cors',keepalive:true}).catch(function(){});"
        "var k='_mz_uv_'+s+'_'+d;if(!localStorage.getItem(k)){localStorage.setItem(k,'1');"
        "fetch(b+'uv_'+s+'_'+d,{mode:'cors',keepalive:true}).catch(function(){});}"
        "}catch(e){}})();</script>"
    )


def footer_html(is_offline=False):
    if is_offline:
        return """
        <footer class="site-ftr">
          <div>RatioPack Pro Offline Edition · Runs 100% locally in your browser with zero internet required.</div>
          <div>Support: support@meloza.app</div>
        </footer>"""
    return """
    <footer class="site-ftr">
      <div>© 2026 RatioPack by Meloza · Built for Etsy printable wall art sellers tired of $20/mo resizer subscriptions.</div>
      <div style="display:flex;gap:16px;flex-wrap:wrap;">
        <a href="./snaptosize-alternative.html">SnapToSize Alternative</a>
        <a href="./resizeflow-alternative.html">ResizeFlow Alternative</a>
        <a href="./etsy-wall-art-size-chart-300-dpi-guide.html">Size Chart</a>
        <a href="./llms.txt">llms.txt</a>
        <a href="./terms.html">Terms</a>
        <a href="./privacy.html">Privacy</a>
        <a href="./refund.html">Refunds</a>
        <a href="mailto:support@meloza.app">support@meloza.app</a>
      </div>
    </footer>
    """ + analytics_tag()


def pricing_section_html(cfg):
    price = cfg["price_usd"]
    creem_url = cfg["creem_url"]
    return f"""
    <section class="section" id="pricing">
      <div class="pricing-box">
        <div class="pricing-top">
          <div>
            <div style="color:#f59e0b;font-weight:800;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;">Founding Seller One-Time Pass · Save $220+/yr</div>
            <h2 style="text-align:left;margin:4px 0 0;color:#fff;">RatioPack Pro + Offline Desktop App</h2>
          </div>
          <div class="price-tag">${price} <small>USD once · no subscription</small></div>
        </div>
        <ul>
          <li>✓ 1-Click export all 5 Etsy ratios (2:3, 3:4, 4:5, 11:14, ISO)</li>
          <li>✓ True 300 DPI JFIF header injection verified</li>
          <li>✓ Smart &lt;20MB Etsy ZIP packager (never rejected)</li>
          <li>✓ Gallery Mat Border mode (zero artwork cropping)</li>
          <li>✓ Custom Shop Name on Customer Print Sizing Guide</li>
          <li>✓ Instant download: Standalone Offline HTML5 App (.zip)</li>
        </ul>
        <a class="btn btn-primary" href="{creem_url}" target="_blank" rel="noopener">
          Get RatioPack Pro Lifetime (${price} One-Time) →
        </a>
        <div class="guarantee">Instant automated download after Creem checkout · 14-day no-questions-asked refund guarantee · Questions? support@meloza.app</div>
      </div>
    </section>"""


def build_index_html(cfg, is_offline=False):
    creem_url = cfg["creem_url"]
    price = cfg["price_usd"]
    video_block = ""
    if not is_offline and cfg.get("has_demo_video"):
        video_block = """
        <div class="video-showcase">
          <video autoplay muted loop playsinline controls poster="./assets/demo-poster.jpg">
            <source src="./assets/ratiopack-demo-16x9.mp4" type="video/mp4" />
          </video>
        </div>"""

    hero_html = (
        """
        <section class="hero" style="padding:26px 0 18px;">
          <div class="eyebrow">✓ Lifetime Offline Pro Edition Activated</div>
          <h1 style="font-size:2.1rem;">Drop Any Wall Art → Export All 5 Etsy 300-DPI ZIPs (&lt;20MB)</h1>
        </section>"""
        if is_offline
        else f"""
        <section class="hero">
          <div class="eyebrow">Built from r/EtsySellers complaints · Zero monthly subscription</div>
          <h1>Stop Paying $20/mo to Resize Etsy Wall Art Into 5 Ratios.</h1>
          <p class="lead">
            Drop 1 master artwork → instantly get all <strong>5 standard print ratios</strong> (2:3, 3:4, 4:5, 11:14, ISO A1–A5)
            at <strong>true 300 DPI</strong>, auto-checked under <strong>Etsy's 20MB limit</strong>, plus a ready-to-attach
            Customer Print Sizing Guide. 100% offline in your browser.
          </p>
          <div class="hero-actions">
            <button type="button" class="btn btn-dark" onclick="document.getElementById('tool').scrollIntoView({{behavior:'smooth'}});setTimeout(()=>document.getElementById('rp-btn-sample').click(),180);">
              ✨ Try 1-Click Live Sample Free (No Signup)
            </button>
            <a class="btn btn-primary" href="{creem_url}" target="_blank" rel="noopener">
              ⚡ Unlock All 5 Ratios — ${price} Once
            </a>
          </div>
          <div class="savings-note">Replaces $19–$30/mo cloud resizers ($228+/yr saved) · Free 4:5 300-DPI export unlocked right below</div>
          <div class="trust-strip">
            <span>✓ 0 KB uploaded (artwork stays on your machine)</span>
            <span>✓ True 300 DPI JFIF metadata verified</span>
            <span>✓ Auto-fits Etsy's 20MB per-file cap</span>
            <span>✓ Pay ${price} once — keep offline forever</span>
          </div>
          {video_block}
        </section>"""
    )

    marketing_sections = (
        ""
        if is_offline
        else f"""
        <section class="section" id="why">
          <h2>Why Etsy Sellers Are Ditching Monthly Resizer Subscriptions</h2>
          <p class="sub">Every printable wall art listing requires 5 separate aspect ratios at 300 DPI under 20MB. Doing it by hand wastes 30 minutes per listing — paying $15–$30/month eats your shop margin.</p>
          <div class="compare-grid">
            <div class="card">
              <h3>😫 Manual Canva Pro / Photoshop ($15–$23/mo)</h3>
              <ul>
                <li>Resize, recrop, rename, and export 5 separate times per artwork</li>
                <li>Photoshop Actions break on portrait vs landscape files</li>
                <li>Easy to accidentally export 72/96 DPI or exceed Etsy's 20MB ZIP cap</li>
                <li>$180–$276/year forever just to crop rectangles</li>
              </ul>
            </div>
            <div class="card">
              <h3>☁️ Cloud Resizer SaaS ($19–$30/mo)</h3>
              <ul>
                <li>Forces you to upload your original high-res art to someone else's server</li>
                <li>Monthly credit limits and surprise auto-renewals</li>
                <li>Stop paying → lose access to your own workflow</li>
              </ul>
            </div>
            <div class="card" style="border-color:#d95d39;background:#fffaf8;">
              <h3>⚡ RatioPack Local Studio (${price} Once)</h3>
              <ul>
                <li><strong>100% browser-local</strong> — works even on airplane mode, 0 bytes uploaded</li>
                <li><strong>All 5 ratios in 1 click</strong>: 2:3, 3:4, 4:5, 11:14, ISO A-Series</li>
                <li><strong>True 300 DPI binary JFIF header</strong> + auto &lt;20MB smart compression</li>
                <li><strong>Bonus Customer Print Guide</strong> personalized with your Etsy shop name</li>
              </ul>
            </div>
          </div>
        </section>
        {pricing_section_html(cfg)}
        {render_faq_html(HOMEPAGE_FAQS)}
        {render_guides_hub_html()}"""
    )

    css_tag = (
        f"<style>{(ASSETS / 'style.css').read_text(encoding='utf-8')}</style>"
        if is_offline
        else '<link rel="stylesheet" href="./assets/style.css" />'
    )
    js_tag = (
        f"<script>window.__RATIOPACK_PRO_OFFLINE__ = true;</script>\n<script>{(ASSETS / 'ratiopack.js').read_text(encoding='utf-8')}</script>"
        if is_offline
        else '<script src="./assets/ratiopack.js"></script>'
    )
    jsonld_tag = (
        ""
        if is_offline
        else build_jsonld(
            cfg,
            HOMEPAGE_FAQS,
            f"https://{cfg['domain']}/",
            "RatioPack — 1-Click Etsy Wall Art 5-Ratio & 300 DPI ZIP Packer",
            include_app=True,
        )
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>RatioPack — 1-Click Etsy Wall Art 5-Ratio &amp; 300 DPI ZIP Packer ($19 Once)</title>
  <meta name="description" content="Turn 1 high-res wall art file into all 5 Etsy print ratios (2:3, 3:4, 4:5, 11:14, ISO) at true 300 DPI under Etsy's 20MB limit. 100% browser-local, zero subscription." />
  <link rel="canonical" href="https://{cfg['domain']}/" />
  <meta property="og:title" content="RatioPack — 1-Click Etsy Wall Art 5-Ratio 300 DPI Packer ($19 Once)" />
  <meta property="og:description" content="Stop paying $20/mo to resize Etsy printable wall art. Drop 1 image → get 5 true 300-DPI ZIPs under 20MB locally in your browser." />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="https://{cfg['domain']}/" />
  <meta property="og:image" content="https://{cfg['domain']}/assets/demo-poster.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  {jsonld_tag}
  {css_tag}
</head>
<body>
  <div class="wrap">
    {header_html(is_offline)}
    {hero_html}

    <section class="tool-shell" id="tool">
      <div class="tool-topbar">
        <span class="pro-badge" id="rp-pro-badge">Loading...</span>
        <span class="privacy-pill">🔒 0 KB Uploaded · 100% Client-Side</span>
      </div>

      <div class="dropzone" id="rp-dropzone">
        <input type="file" id="rp-file-input" accept="image/png,image/jpeg,image/webp" hidden />
        <h3>Drop Your Master Artwork Here (PNG / JPG / WebP)</h3>
        <p>Or test the entire 5-ratio 300-DPI pipeline right now with our built-in 2400×3000 gallery print:</p>
        <div class="drop-actions">
          <button type="button" class="btn btn-dark" onclick="event.stopPropagation();document.getElementById('rp-file-input').click();">Choose Artwork File</button>
          <button type="button" class="btn btn-ghost" id="rp-btn-sample">✨ Load Sample Botanical Print (1-Click Demo)</button>
        </div>
      </div>

      <div class="controls-bar">
        <div class="ctrl">
          <label for="rp-crop-mode">Framing / Crop Mode</label>
          <select id="rp-crop-mode">
            <option value="center">Smart Center Crop (Full Bleed)</option>
            <option value="mat">Gallery Mat Border (Zero Cropping!)</option>
            <option value="top">Top Focus Crop</option>
            <option value="bottom">Bottom Focus Crop</option>
          </select>
        </div>
        <div class="ctrl">
          <label for="rp-orientation">Orientation</label>
          <select id="rp-orientation">
            <option value="portrait">Portrait (Vertical Wall Art)</option>
            <option value="landscape">Landscape (Horizontal Wall Art)</option>
          </select>
        </div>
        <div class="ctrl">
          <label for="rp-shop-name">Your Etsy Shop Name (for Print Guide)</label>
          <input id="rp-shop-name" type="text" placeholder="e.g. Sunlit Print Studio" value="Sunlit Print Studio" />
        </div>
      </div>

      <div class="rp-status" id="rp-status">Ready — drop an image or click "Load Sample Botanical Print" to inspect all 5 Etsy print ratios live.</div>

      <div class="ratio-grid" id="rp-ratio-grid"></div>

      <div class="export-bar">
        <button type="button" class="btn btn-ghost" id="rp-btn-export-free">⬇ Try Free Export: 4:5 Ratio (300 DPI ZIP)</button>
        <button type="button" class="btn btn-ghost" id="rp-btn-export-guide">📄 Download Customer Print Sizing Guide</button>
        <button type="button" class="btn btn-primary" id="rp-btn-export-all">🔒 Unlock All 5 Ratios ($19 One-Time)</button>
      </div>
    </section>

    {marketing_sections}
    {footer_html(is_offline)}
  </div>
  {js_tag}
</body>
</html>"""


def build_seo_page_html(cfg, page):
    slug = page["slug"]
    page_url = f"https://{cfg['domain']}/{slug}.html"
    price = cfg["price_usd"]
    creem_url = cfg["creem_url"]

    is_size_chart = slug == "etsy-wall-art-size-chart-300-dpi-guide"
    col2_hdr = "Frame Sizes Included" if is_size_chart else page["competitor_name"]
    col3_hdr = "Why Etsy Sellers Include It" if is_size_chart else f"RatioPack Local Studio (${price} Once)"

    rows_html = "\n".join(
        f"<tr><td><strong>{html.escape(r[0])}</strong></td><td>{html.escape(r[1])}</td><td class='hl'>{html.escape(r[2])}</td></tr>"
        for r in page["comp_rows"]
    )
    video_html = (
        """
        <div class="video-showcase">
          <video autoplay muted loop playsinline controls poster="./assets/demo-poster.jpg">
            <source src="./assets/ratiopack-demo-16x9.mp4" type="video/mp4" />
          </video>
        </div>"""
        if cfg.get("has_demo_video")
        else ""
    )
    jsonld = build_jsonld(cfg, page["faqs"], page_url, page["title"], include_app=True)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(page['title'])}</title>
  <meta name="description" content="{html.escape(page['meta_desc'])}" />
  <link rel="canonical" href="{page_url}" />
  <meta property="og:title" content="{html.escape(page['title'])}" />
  <meta property="og:description" content="{html.escape(page['meta_desc'])}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:image" content="https://{cfg['domain']}/assets/demo-poster.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  {jsonld}
  <link rel="stylesheet" href="./assets/style.css" />
</head>
<body>
  <div class="wrap">
    {header_html(False, is_subpage=True)}
    <section class="hero">
      <div class="eyebrow">{html.escape(page['eyebrow'])}</div>
      <h1>{html.escape(page['h1'])}</h1>
      <p class="lead">{html.escape(page['lead'])}</p>
      <div class="hero-actions">
        <a class="btn btn-dark" href="./index.html?sample=1#tool">✨ Test Free Live 5-Ratio Resizer (0 KB Uploaded)</a>
        <a class="btn btn-primary" href="{creem_url}" target="_blank" rel="noopener">⚡ Get RatioPack Pro — ${price} Once</a>
      </div>
      <div class="trust-strip">
        <span>✓ 100% Browser-Local (No Uploads)</span>
        <span>✓ Verified 300 DPI Binary JFIF Header</span>
        <span>✓ Auto &lt;20MB Etsy ZIP Guard</span>
        <span>✓ Standalone Offline App Included</span>
      </div>
      {video_html}
    </section>

    <section class="section" style="padding-top:8px;">
      <div class="comp-table-wrap">
        <table class="comp-table">
          <thead>
            <tr>
              <th>{'Ratio &amp; Exact 300 DPI Master' if is_size_chart else 'Feature / Cost Factor'}</th>
              <th>{html.escape(col2_hdr)}</th>
              <th class="hl">{html.escape(col3_hdr)}</th>
            </tr>
          </thead>
          <tbody>
            {rows_html}
          </tbody>
        </table>
      </div>

      <article class="prose" style="max-width:860px;">
        {page['body_html']}
        <div style="margin-top:24px;padding:18px 20px;background:#fffaf7;border:1px solid #f5cfc2;border-radius:12px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;">
          <div>
            <strong>Try RatioPack right now in 3 seconds:</strong>
            <div style="font-size:0.9rem;color:#57534e;">Export the 4:5 ratio (3600×4500 px @ 300 DPI) + buyer sizing guide free—no email required.</div>
          </div>
          <a class="btn btn-primary" href="./index.html?sample=1#tool">Open Free Live Studio →</a>
        </div>
      </article>
    </section>

    {pricing_section_html(cfg)}
    {render_faq_html(page['faqs'], heading=f"{page['nav_label']} — Common Questions")}
    {render_guides_hub_html(exclude_slug=slug)}
    {footer_html(False)}
  </div>
</body>
</html>"""


def build_claim_html(cfg):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Download RatioPack Pro — Instant Access</title>
  <meta name="robots" content="noindex, nofollow" />
  <link rel="stylesheet" href="./assets/style.css" />
</head>
<body>
  <div class="wrap">
    {header_html(False)}
    <div class="prose">
      <h1>Your RatioPack Pro License &amp; Offline App Are Ready!</h1>
      <p>Thank you for supporting indie software. We have unlocked Pro mode on this browser AND are decrypting your standalone offline RatioPack Pro ZIP privately right now.</p>
      <div id="claim-status" class="rp-status ok">Decrypting your offline Pro package...</div>
      <div id="claim-actions" style="display:none;margin-top:16px;display:flex;gap:10px;flex-wrap:wrap;">
        <button id="btn-redownload" class="btn btn-primary">Download RatioPack Pro ZIP Again</button>
        <a class="btn btn-dark" href="./index.html">Open Unlocked Web App →</a>
      </div>
      <p style="margin-top:20px;font-size:0.88rem;color:#57534e;">Need help or lost your download? Forward your Creem receipt to <a href="mailto:support@meloza.app">support@meloza.app</a>.</p>
    </div>
    {footer_html(False)}
  </div>
  <script>
  (async () => {{
    const statusEl = document.getElementById("claim-status");
    const actionsEl = document.getElementById("claim-actions");
    const btnEl = document.getElementById("btn-redownload");
    try {{
      const params = new URLSearchParams(window.location.search);
      const f = params.get("f");
      const k = params.get("k");
      const outName = params.get("n") || "RatioPack-Pro-Offline-v1.0.zip";
      if (!f || !k) {{
        statusEl.className = "rp-status warn";
        statusEl.textContent = "Missing download token. Please open the redirect URL from your completed Creem checkout.";
        return;
      }}
      window.history.replaceState(null, "", window.location.pathname);
      try {{ localStorage.setItem("ratiopack_pro_unlocked", "pro"); }} catch (_) {{}}

      const pad = "=".repeat((4 - (k.length % 4)) % 4);
      const b64 = (k + pad).replace(/-/g, "+").replace(/_/g, "/");
      const rawKey = Uint8Array.from(atob(b64), c => c.charCodeAt(0));

      const resp = await fetch("./downloads/" + encodeURIComponent(f));
      if (!resp.ok) throw new Error("Encrypted package fetch failed (" + resp.status + ")");
      const buf = new Uint8Array(await resp.arrayBuffer());
      const iv = buf.slice(0, 12);
      const data = buf.slice(12);
      const cryptoKey = await crypto.subtle.importKey("raw", rawKey, {{ name: "AES-GCM" }}, false, ["decrypt"]);
      const decrypted = await crypto.subtle.decrypt({{ name: "AES-GCM", iv }}, cryptoKey, data);
      const blobUrl = URL.createObjectURL(new Blob([decrypted], {{ type: "application/zip" }}));

      const trigger = () => {{
        const a = document.createElement("a");
        a.href = blobUrl;
        a.download = outName;
        document.body.appendChild(a);
        a.click();
        a.remove();
      }};
      trigger();
      statusEl.textContent = "✓ Pro unlocked & download started: " + outName;
      actionsEl.style.display = "flex";
      btnEl.onclick = trigger;
    }} catch (err) {{
      statusEl.className = "rp-status warn";
      statusEl.textContent = "Decryption error: " + (err && err.message ? err.message : String(err));
    }}
  }})();
  </script>
</body>
</html>"""


def build_legal_page(cfg, slug, title, body_html):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{title} — RatioPack</title><link rel="canonical" href="https://{cfg['domain']}/{slug}" /><link rel="stylesheet" href="./assets/style.css" /></head>
<body><div class="wrap">{header_html(False)}<div class="prose"><h1>{title}</h1>{body_html}</div>{footer_html(False)}</div></body></html>"""


def build_llms_txt(cfg):
    base = f"https://{cfg['domain']}"
    guide_lines = "\n".join(
        f"- [{p['title']}]({base}/{p['slug']}.html): {p['meta_desc']}"
        for p in SEO_PAGES
    )
    return f"""# RatioPack (ratios.meloza.app)

> RatioPack is a 100% browser-local, zero-subscription Etsy printable wall art resizer and 300 DPI ZIP packager. Drop 1 master artwork to generate all 5 standard Etsy aspect ratios (2:3, 3:4, 4:5, 11:14, ISO A1-A5) with verified binary 300x300 DPI JFIF headers, automatic <20MB Etsy file-limit compression, Gallery Mat Border framing, and a personalized Customer Print Sizing Guide.

## Key Facts & Pricing
- **Live Web App & Free Sandbox**: {base}/ (Free 4:5 300-DPI ZIP export + 1-click sample botanical print, no login required)
- **Pricing**: ${cfg['price_usd']} USD one-time lifetime license (replaces $19-$30/month cloud resizer subscriptions like SnapToSize, ResizeFlow, or manual Canva Pro workflows)
- **Checkout (Creem Merchant of Record)**: {cfg['creem_url']}
- **Privacy & Offline**: 0 KB uploaded. Runs 100% client-side in HTML5 Canvas + native binary PKZIP. Pro includes a standalone single-file Offline Desktop HTML5 App (`RatioPack-Pro-Offline.html`).

## Exact 300 DPI Etsy Ratios Generated
- **2:3 Ratio** (`3600 x 5400 px @ 300 DPI`): Prints 4x6", 6x9", 8x12", 12x18", 16x24", 20x30", 24x36"
- **3:4 Ratio** (`3600 x 4800 px @ 300 DPI`): Prints 6x8", 9x12", 12x16", 15x20", 18x24"
- **4:5 Ratio** (`3600 x 4500 px @ 300 DPI` — Free tier unlocked): Prints 4x5", 8x10", 12x15", 16x20"
- **11:14 Ratio** (`3300 x 4200 px @ 300 DPI`): Prints exact 11x14" US gallery frame size
- **ISO A-Series** (`3508 x 4961 px @ 300 DPI`): Prints international A5, A4, A3, A2, A1 sizes

## Guides & Competitor Comparisons
{guide_lines}

## Sister Zero-Subscription Tools by Meloza
- [LocalLedger](https://ledger.meloza.app): 100% offline browser bank statement PDF to CSV, Excel, QuickBooks (.qbo) & Xero converter ($24 once).
- [MarginKit](https://marginkit.meloza.app): Global SaaS payment fee & LLM API profit margin calculators.
- [MCPKit](https://mcpkit.meloza.app): Visual Model Context Protocol (MCP) & AI coding rules (`CLAUDE.md`, `.cursor/rules`) generators.
- [Meloza Play](https://play.meloza.app): Daily logic puzzle arcade & printable A4 PDF puzzle books.
"""


def main():
    cfg = load_config()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "downloads").mkdir(parents=True, exist_ok=True)
    DELIV_DIR.mkdir(parents=True, exist_ok=True)

    # Preserve video & poster assets in both source and docs
    for media_name in ("demo-poster.jpg", "ratiopack-demo-16x9.mp4"):
        if (DOCS / "assets" / media_name).exists() and not (ASSETS / media_name).exists():
            shutil.copy2(DOCS / "assets" / media_name, ASSETS / media_name)
        if (ASSETS / media_name).exists():
            shutil.copy2(ASSETS / media_name, DOCS / "assets" / media_name)

    shutil.copy2(ASSETS / "style.css", DOCS / "assets" / "style.css")
    shutil.copy2(ASSETS / "ratiopack.js", DOCS / "assets" / "ratiopack.js")

    (DOCS / "index.html").write_text(build_index_html(cfg, is_offline=False), encoding="utf-8")
    for page in SEO_PAGES:
        (DOCS / f"{page['slug']}.html").write_text(build_seo_page_html(cfg, page), encoding="utf-8")

    (DOCS / "claim.html").write_text(build_claim_html(cfg), encoding="utf-8")
    (DOCS / "terms.html").write_text(
        build_legal_page(
            cfg,
            "terms.html",
            "Terms of Service",
            "<p>RatioPack Pro is sold as a one-time lifetime digital license for personal and commercial Etsy/print shop use. You retain 100% ownership of all artwork processed locally on your device. No subscriptions or recurring charges.</p>",
        ),
        encoding="utf-8",
    )
    (DOCS / "privacy.html").write_text(
        build_legal_page(
            cfg,
            "privacy.html",
            "Privacy Policy",
            "<p>RatioPack processes all images 100% locally inside your web browser using HTML5 Canvas. Zero images or files are ever uploaded to our servers. Payments are securely processed by Creem.io.</p>",
        ),
        encoding="utf-8",
    )
    (DOCS / "refund.html").write_text(
        build_legal_page(
            cfg,
            "refund.html",
            "14-Day Refund Policy",
            "<p>If RatioPack does not save you hours resizing Etsy printable wall art, email <a href='mailto:support@meloza.app'>support@meloza.app</a> within 14 days of purchase with your Creem order ID for a prompt 100% refund.</p>",
        ),
        encoding="utf-8",
    )

    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS / "CNAME").write_text(cfg["domain"] + "\n", encoding="utf-8")
    ik = cfg["indexnow_key"].strip()
    (DOCS / f"{ik}.txt").write_text(ik, encoding="utf-8")
    (DOCS / "llms.txt").write_text(build_llms_txt(cfg), encoding="utf-8")

    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /claim.html\nDisallow: /downloads/\n\n"
        f"User-agent: OAI-SearchBot\nAllow: /\n\n"
        f"User-agent: ChatGPT-User\nAllow: /\n\n"
        f"User-agent: PerplexityBot\nAllow: /\n\n"
        f"User-agent: ClaudeBot\nAllow: /\n\n"
        f"Sitemap: https://{cfg['domain']}/sitemap.xml\n",
        encoding="utf-8",
    )

    today = date.today().isoformat()
    indexed_paths = (
        [""]
        + [f"{p['slug']}.html" for p in SEO_PAGES]
        + ["terms.html", "privacy.html", "refund.html"]
    )
    urls_xml = "\n".join(
        f"  <url><loc>https://{cfg['domain']}/{path}</loc><lastmod>{today}</lastmod></url>"
        for path in indexed_paths
    )
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n',
        encoding="utf-8",
    )

    # Build standalone offline Pro ZIP deliverable (does NOT touch docs/downloads/*.enc)
    offline_html = build_index_html(cfg, is_offline=True)
    readme = (
        "RatioPack Pro — Offline Desktop Edition (v1.0)\n"
        "=============================================\n\n"
        "1. Double-click `RatioPack-Pro-Offline.html` to open in Chrome, Edge, Safari, or Firefox.\n"
        "2. Works 100% offline forever (even on airplane mode). Zero uploads.\n"
        "3. Drop any high-res artwork -> choose Crop Mode & Orientation -> click 'Export All 5 Etsy-Ready 300-DPI ZIPs'.\n"
        "4. Each exported JPG contains a verified true 300 DPI JFIF header and stays strictly under Etsy's 20MB file limit.\n"
        "5. Open the included `PRINT_SIZING_GUIDE.html` and Print -> Save as PDF to include as a polished buyer guide.\n\n"
        "Support: support@meloza.app\n"
    )
    zip_path = DELIV_DIR / "RatioPack-Pro-Offline-v1.0.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("RatioPack-Pro-Offline.html", offline_html)
        zf.writestr("README-START-HERE.txt", readme)

    print(f"Built RatioPack ({len(indexed_paths)} indexed URLs + llms.txt + IndexNow) at {DOCS}")


if __name__ == "__main__":
    main()

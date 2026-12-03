#!/usr/bin/env python3
"""
Builds RatioPack (ratios.meloza.app) static site + standalone offline Pro ZIP deliverable.
"""
import json
import os
import shutil
import zipfile
from pathlib import Path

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
}


def load_config():
    if CONFIG_PATH.exists():
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return {**DEFAULT_CFG, **cfg}
    CONFIG_PATH.write_text(json.dumps(DEFAULT_CFG, indent=2), encoding="utf-8")
    return DEFAULT_CFG


def header_html(is_offline=False):
    nav = (
        '<span class="brand-tag">OFFLINE PRO EDITION · UNLOCKED</span>'
        if is_offline
        else '<nav class="nav-links">'
        '<a href="#tool">Live Tool</a>'
        '<a href="#why">Why $19 Once?</a>'
        '<a href="#pricing" class="cta-sm">Get Lifetime Pro ($19)</a>'
        "</nav>"
    )
    return f"""
    <header class="site-hdr">
      <a class="brand" href="./index.html">Ratio<span>Pack</span> <span class="brand-tag">100% Local · 300 DPI</span></a>
      {nav}
    </header>"""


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
        <a href="./terms.html">Terms</a>
        <a href="./privacy.html">Privacy</a>
        <a href="./refund.html">Refunds</a>
        <a href="mailto:support@meloza.app">support@meloza.app</a>
      </div>
    </footer>"""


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
                <li>Easy to accidentally export 72 DPI or exceed Etsy's 20MB ZIP cap</li>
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

        <section class="section" id="pricing">
          <div class="pricing-box">
            <div class="pricing-top">
              <div>
                <div style="color:#f59e0b;font-weight:800;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;">Founding Seller One-Time Pass</div>
                <h2 style="text-align:left;margin:4px 0 0;color:#fff;">RatioPack Pro + Offline App</h2>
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


def build_legal_page(cfg, title, body_html):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{title} — RatioPack</title><link rel="stylesheet" href="./assets/style.css" /></head>
<body><div class="wrap">{header_html(False)}<div class="prose"><h1>{title}</h1>{body_html}</div>{footer_html(False)}</div></body></html>"""


def main():
    cfg = load_config()
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "downloads").mkdir(parents=True, exist_ok=True)
    DELIV_DIR.mkdir(parents=True, exist_ok=True)

    shutil.copy2(ASSETS / "style.css", DOCS / "assets" / "style.css")
    shutil.copy2(ASSETS / "ratiopack.js", DOCS / "assets" / "ratiopack.js")

    (DOCS / "index.html").write_text(build_index_html(cfg, is_offline=False), encoding="utf-8")
    (DOCS / "claim.html").write_text(build_claim_html(cfg), encoding="utf-8")
    (DOCS / "terms.html").write_text(
        build_legal_page(
            cfg,
            "Terms of Service",
            "<p>RatioPack Pro is sold as a one-time lifetime digital license for personal and commercial Etsy/print shop use. You retain 100% ownership of all artwork processed locally on your device. No subscriptions or recurring charges.</p>",
        ),
        encoding="utf-8",
    )
    (DOCS / "privacy.html").write_text(
        build_legal_page(
            cfg,
            "Privacy Policy",
            "<p>RatioPack processes all images 100% locally inside your web browser using HTML5 Canvas. Zero images or files are ever uploaded to our servers. Payments are securely processed by Creem.io.</p>",
        ),
        encoding="utf-8",
    )
    (DOCS / "refund.html").write_text(
        build_legal_page(
            cfg,
            "14-Day Refund Policy",
            "<p>If RatioPack does not save you hours resizing Etsy printable wall art, email <a href='mailto:support@meloza.app'>support@meloza.app</a> within 14 days of purchase with your Creem order ID for a prompt 100% refund.</p>",
        ),
        encoding="utf-8",
    )
    (DOCS / "CNAME").write_text(cfg["domain"] + "\n", encoding="utf-8")
    (DOCS / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{cfg['domain']}/sitemap.xml\n", encoding="utf-8")
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>https://{cfg['domain']}/</loc></url>\n"
        f"</urlset>\n",
        encoding="utf-8",
    )

    # Build standalone offline Pro ZIP deliverable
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

    print(f"Built RatioPack site at {DOCS} and offline deliverable at {zip_path} ({zip_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

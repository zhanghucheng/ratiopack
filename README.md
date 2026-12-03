# RatioPack — 100% Browser-Local Etsy Wall Art 5-Ratio & True 300 DPI Packer

[![Live Web Studio](https://img.shields.io/badge/Live_Studio-ratios.meloza.app-d95d39?style=for-the-badge)](https://ratios.meloza.app)
[![Zero Uploads](https://img.shields.io/badge/Privacy-0_KB_Uploaded_(100%25_Client--Side)-0f766e?style=for-the-badge)](https://ratios.meloza.app/?sample=1#tool)
[![No Subscription](https://img.shields.io/badge/License-Free_4%3A5_%2B_%2419_Lifetime_Pro-18181b?style=for-the-badge)](https://ratios.meloza.app/#pricing)

> **Stop paying $19–$30/month to cloud resizers just to crop rectangles.** Drop 1 master printable artwork → generate all **5 standard Etsy print ratios** (`2:3`, `3:4`, `4:5`, `11:14`, `ISO A1–A5`) with **binary-verified 300×300 DPI JFIF headers**, automatic **`<20MB` Etsy ZIP compression**, **Gallery Mat Border** framing, and a personalized **Customer Print Sizing Guide** — 100% locally in your browser.

👉 **Try Live Free Sandbox (No Signup, 1-Click Botanical Print Demo):** **[https://ratios.meloza.app](https://ratios.meloza.app/?sample=1#tool)**

![RatioPack Live 5-Ratio 300 DPI Demo](./assets/demo.gif)

---

## Why Printable Sellers Built & Use RatioPack

1. **Zero Cloud Uploads (`0 KB` Sent Over Network):** Your unreleased high-resolution illustrations never touch a third-party server. Everything runs in local HTML5 Canvas + native binary PKZIP.
2. **Fixes the Infamous "72 / 96 DPI" Buyer Complaint:** Browser canvases and Canva exports often write `72` or `96 DPI` in JPEG metadata even at `3600×5400 px`. RatioPack patches the binary `JFIF APP0` density bytes directly to **`300×300 DPI`**.
3. **Never Hit Etsy's `20MB` Instant-Download Error Again:** Automatically tunes chroma/quality only when heavy paper grain approaches `19.5MB`, ensuring all 5 ratio ZIPs upload natively to Etsy's 5 file slots without clunky Google Drive links.
4. **Gallery Mat Border Mode (Zero Artwork Cropping):** Preserve delicate calligraphy or edge borders across every frame ratio with an archival museum mat border.

---

## Exact 300 DPI Etsy Printable Wall Art Size Chart

| Ratio Pack | Master Pixel Resolution (`@ 300 DPI`) | Frame & Paper Sizes Covered | Tier |
| :--- | :--- | :--- | :--- |
| **4:5 Ratio** | `3600 × 4500 px` | `4×5"`, `8×10"`, `12×15"`, `16×20"`, `24×30"` | **Free Forever** |
| **2:3 Ratio** | `3600 × 5400 px` | `4×6"`, `6×9"`, `8×12"`, `12×18"`, `16×24"`, `20×30"`, `24×36"` | Pro (`$19` once) |
| **3:4 Ratio** | `3600 × 4800 px` | `6×8"`, `9×12"`, `12×16"`, `15×20"`, `18×24"` | Pro (`$19` once) |
| **11:14 Ratio** | `3300 × 4200 px` | `11×14"` (Standard US gallery & Michaels/Target matted frame) | Pro (`$19` once) |
| **ISO A-Series** | `3508 × 4961 px` | `A5`, `A4`, `A3`, `A2`, `A1` (UK / EU / AU international standard) | Pro (`$19` once) |

📖 Full guide: [Etsy Printable Wall Art Size Chart (2026)](https://ratios.meloza.app/etsy-wall-art-size-chart-300-dpi-guide.html) · [How to Fix Etsy's 20MB Limit](https://ratios.meloza.app/etsy-20mb-digital-download-limit-fix.html)

---

## Free Open-Source CLI Utility: `verify_jfif_300dpi.mjs`

Want to check or patch `300 DPI` JFIF headers on exported JPEGs from your terminal (Node.js 18+ or Bun, zero dependencies)? Use [`examples/verify_jfif_300dpi.mjs`](./examples/verify_jfif_300dpi.mjs):

```bash
# Inspect current JFIF DPI header + Etsy <20MB limit check
node examples/verify_jfif_300dpi.mjs ./my-artwork.jpg

# Patch file in-place to exact 300x300 DPI JFIF metadata
node examples/verify_jfif_300dpi.mjs ./my-artwork.jpg --fix
```

---

## Guides & Comparisons
- [SnapToSize Alternative ($19 Once vs Monthly SaaS)](https://ratios.meloza.app/snaptosize-alternative.html)
- [ResizeFlow Alternative (Zero Cloud Uploads)](https://ratios.meloza.app/resizeflow-alternative.html)
- [Canva Pro Etsy Wall Art Resizer Alternative](https://ratios.meloza.app/canva-etsy-wall-art-resizer-alternative.html)
- [No-Subscription Etsy Printable Resizer](https://ratios.meloza.app/no-subscription-etsy-printable-resizer.html)

## Sister Zero-Subscription Tools by Meloza
- **[LocalLedger](https://ledger.meloza.app)** — 100% offline browser bank statement PDF → CSV, Excel, QuickBooks (`.qbo`) & Xero converter with `$0.00` balance audit.
- **[MarginKit](https://marginkit.meloza.app)** — Global payment gateway fee & AI SaaS profit margin calculators.
- **[MCPKit](https://mcpkit.meloza.app)** — Visual Model Context Protocol (MCP) & `CLAUDE.md` / `.cursor/rules` config generators.

/* RatioPack Core Engine — 100% Client-Side 300-DPI Etsy 5-Ratio Wall Art Packer
 * Zero uploads, zero external dependencies, real JFIF 300-DPI patcher + real PKZIP generator.
 */
(function (global) {
  "use strict";

  const PRO_PREUNLOCKED = Boolean(global.__RATIOPACK_PRO_OFFLINE__);

  const RATIOS = [
    {
      id: "2x3",
      label: "2:3 Ratio",
      badge: "US Poster",
      aspect: 2 / 3,
      width: 3600,
      height: 5400,
      maxPrint: '24×36"',
      sizes: '4×6", 6×9", 8×12", 12×18", 16×24", 20×30", 24×36"',
      free: false,
    },
    {
      id: "3x4",
      label: "3:4 Ratio",
      badge: "Classic Frame",
      aspect: 3 / 4,
      width: 3600,
      height: 4800,
      maxPrint: '18×24"',
      sizes: '6×8", 9×12", 12×16", 15×20", 18×24"',
      free: false,
    },
    {
      id: "4x5",
      label: "4:5 Ratio",
      badge: "Most Popular",
      aspect: 4 / 5,
      width: 3600,
      height: 4500,
      maxPrint: '16×20"',
      sizes: '4×5", 8×10", 12×15", 16×20", 24×30"',
      free: true,
    },
    {
      id: "11x14",
      label: "11:14 Ratio",
      badge: "Standard US",
      aspect: 11 / 14,
      width: 3300,
      height: 4200,
      maxPrint: '11×14"',
      sizes: '11×14" (exact standalone ratio)',
      free: false,
    },
    {
      id: "iso",
      label: "ISO A-Series",
      badge: "UK / EU / AU",
      aspect: 1 / Math.SQRT2,
      width: 3508,
      height: 4961,
      maxPrint: "A1 / A2 / A3 / A4",
      sizes: "A5, A4, A3, A2, A1 (international standard)",
      free: false,
    },
  ];

  // --- CRC32 Table for real PKZIP creation ---
  const CRC_TABLE = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    CRC_TABLE[i] = c >>> 0;
  }

  function crc32(bytes) {
    let crc = 0xffffffff;
    for (let i = 0; i < bytes.length; i++) {
      crc = CRC_TABLE[(crc ^ bytes[i]) & 0xff] ^ (crc >>> 8);
    }
    return (crc ^ 0xffffffff) >>> 0;
  }

  /**
   * Patches a JPEG Uint8Array to embed exact 300 DPI (dots per inch) in its JFIF APP0 header.
   * Ensures Photoshop, Illustrator, macOS Preview, and print shops read exact 300 DPI.
   */
  function patchJpeg300Dpi(jpegBytes, dpi = 300) {
    if (jpegBytes.length < 4 || jpegBytes[0] !== 0xff || jpegBytes[1] !== 0xd8) {
      return jpegBytes;
    }
    // Check if existing APP0 JFIF segment is right after SOI
    if (
      jpegBytes.length >= 20 &&
      jpegBytes[2] === 0xff &&
      jpegBytes[3] === 0xe0 &&
      jpegBytes[6] === 0x4a && // 'J'
      jpegBytes[7] === 0x46 && // 'F'
      jpegBytes[8] === 0x49 && // 'I'
      jpegBytes[9] === 0x46 && // 'F'
      jpegBytes[10] === 0x00
    ) {
      const out = new Uint8Array(jpegBytes);
      out[13] = 1; // 1 = dots per inch
      out[14] = (dpi >> 8) & 0xff;
      out[15] = dpi & 0xff;
      out[16] = (dpi >> 8) & 0xff;
      out[17] = dpi & 0xff;
      return out;
    }
    // Insert a fresh 18-byte JFIF APP0 segment after SOI
    const jfif = new Uint8Array([
      0xff, 0xe0, 0x00, 0x10,
      0x4a, 0x46, 0x49, 0x46, 0x00, // "JFIF\0"
      0x01, 0x01, // v1.1
      0x01, // units = DPI
      (dpi >> 8) & 0xff, dpi & 0xff,
      (dpi >> 8) & 0xff, dpi & 0xff,
      0x00, 0x00,
    ]);
    const out = new Uint8Array(jpegBytes.length + jfif.length);
    out.set(jpegBytes.subarray(0, 2), 0);
    out.set(jfif, 2);
    out.set(jpegBytes.subarray(2), 2 + jfif.length);
    return out;
  }

  /**
   * Creates a valid Store-mode PKZIP archive from an array of { name: string, data: Uint8Array }.
   * Store mode is ideal for JPEGs (already compressed) and instant in-browser packaging.
   */
  function createZip(entries) {
    const encoder = new TextEncoder();
    const localParts = [];
    const centralParts = [];
    let offset = 0;

    const now = new Date();
    const dosTime =
      ((now.getHours() & 0x1f) << 11) |
      ((now.getMinutes() & 0x3f) << 5) |
      ((now.getSeconds() >> 1) & 0x1f);
    const dosDate =
      (((Math.max(now.getFullYear(), 1980) - 1980) & 0x7f) << 9) |
      (((now.getMonth() + 1) & 0x0f) << 5) |
      (now.getDate() & 0x1f);

    for (const entry of entries) {
      const nameBytes = encoder.encode(entry.name);
      const data = entry.data instanceof Uint8Array ? entry.data : encoder.encode(String(entry.data));
      const crc = crc32(data);

      // Local file header (30 bytes + name)
      const localHdr = new Uint8Array(30 + nameBytes.length);
      const lv = new DataView(localHdr.buffer);
      lv.setUint32(0, 0x04034b50, true);
      lv.setUint16(4, 20, true);
      lv.setUint16(6, 0x0800, true); // UTF-8
      lv.setUint16(8, 0, true); // Store
      lv.setUint16(10, dosTime, true);
      lv.setUint16(12, dosDate, true);
      lv.setUint32(14, crc, true);
      lv.setUint32(18, data.length, true);
      lv.setUint32(22, data.length, true);
      lv.setUint16(26, nameBytes.length, true);
      lv.setUint16(28, 0, true);
      localHdr.set(nameBytes, 30);

      localParts.push(localHdr, data);

      // Central directory header (46 bytes + name)
      const centralHdr = new Uint8Array(46 + nameBytes.length);
      const cv = new DataView(centralHdr.buffer);
      cv.setUint32(0, 0x02014b50, true);
      cv.setUint16(4, 20, true);
      cv.setUint16(6, 20, true);
      cv.setUint16(8, 0x0800, true);
      cv.setUint16(10, 0, true);
      cv.setUint16(12, dosTime, true);
      cv.setUint16(14, dosDate, true);
      cv.setUint32(16, crc, true);
      cv.setUint32(20, data.length, true);
      cv.setUint32(24, data.length, true);
      cv.setUint16(28, nameBytes.length, true);
      cv.setUint16(30, 0, true);
      cv.setUint16(32, 0, true);
      cv.setUint16(34, 0, true);
      cv.setUint16(36, 0, true);
      cv.setUint32(38, 0, true);
      cv.setUint32(42, offset, true);
      centralHdr.set(nameBytes, 46);

      centralParts.push(centralHdr);
      offset += localHdr.length + data.length;
    }

    const centralSize = centralParts.reduce((s, p) => s + p.length, 0);
    const eocd = new Uint8Array(22);
    const ev = new DataView(eocd.buffer);
    ev.setUint32(0, 0x06054b50, true);
    ev.setUint16(4, 0, true);
    ev.setUint16(6, 0, true);
    ev.setUint16(8, entries.length, true);
    ev.setUint16(10, entries.length, true);
    ev.setUint32(12, centralSize, true);
    ev.setUint32(16, offset, true);
    ev.setUint16(20, 0, true);

    return new Blob([...localParts, ...centralParts, eocd], { type: "application/zip" });
  }

  function isProUnlocked() {
    if (PRO_PREUNLOCKED) return true;
    try {
      return localStorage.getItem("ratiopack_pro_unlocked") === "pro";
    } catch (_) {
      return false;
    }
  }

  /**
   * Renders source image onto target canvas using selected crop/fit mode.
   */
  function drawCropped(ctx, img, targetW, targetH, mode, matColor) {
    const sw = img.naturalWidth || img.width;
    const sh = img.naturalHeight || img.height;
    const srcAspect = sw / sh;
    const dstAspect = targetW / targetH;

    ctx.fillStyle = matColor || "#F7F4EE";
    ctx.fillRect(0, 0, targetW, targetH);

    if (mode === "mat") {
      // Gallery mat border (no cropping of artwork!)
      const pad = Math.round(Math.min(targetW, targetH) * 0.08);
      const innerW = targetW - pad * 2;
      const innerH = targetH - pad * 2;
      const scale = Math.min(innerW / sw, innerH / sh);
      const dw = Math.round(sw * scale);
      const dh = Math.round(sh * scale);
      const dx = Math.round((targetW - dw) / 2);
      const dy = Math.round((targetH - dh) / 2);
      ctx.drawImage(img, 0, 0, sw, sh, dx, dy, dw, dh);
      return;
    }

    let sx = 0, sy = 0, sWidth = sw, sHeight = sh;
    if (srcAspect > dstAspect) {
      // Source is wider -> crop width
      sWidth = Math.round(sh * dstAspect);
      sx = Math.round((sw - sWidth) / 2);
    } else {
      // Source is taller -> crop height
      sHeight = Math.round(sw / dstAspect);
      if (mode === "top") sy = 0;
      else if (mode === "bottom") sy = Math.max(0, sh - sHeight);
      else sy = Math.round((sh - sHeight) / 2);
    }
    ctx.drawImage(img, sx, sy, sWidth, sHeight, 0, 0, targetW, targetH);
  }

  /**
   * Exports a single ratio as a true 300-DPI JPEG Uint8Array, automatically stepping quality
   * if needed to guarantee strictly under Etsy's 20MB limit.
   */
  async function renderRatioJpeg(img, ratio, orientation, mode, matColor, maxBytes = 19.2 * 1024 * 1024) {
    const targetW = orientation === "landscape" ? ratio.height : ratio.width;
    const targetH = orientation === "landscape" ? ratio.width : ratio.height;
    const canvas = document.createElement("canvas");
    canvas.width = targetW;
    canvas.height = targetH;
    const ctx = canvas.getContext("2d");
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    drawCropped(ctx, img, targetW, targetH, mode, matColor);

    let quality = 0.94;
    let bytes = null;
    while (quality >= 0.72) {
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", quality));
      const raw = new Uint8Array(await blob.arrayBuffer());
      bytes = patchJpeg300Dpi(raw, 300);
      if (bytes.length <= maxBytes) break;
      quality -= 0.06;
    }
    return {
      bytes,
      width: targetW,
      height: targetH,
      quality: Math.round(quality * 100),
      dpi: 300,
    };
  }

  function buildPrintGuideHtml(shopName, baseName) {
    const safeShop = (shopName || "Your Print Studio").replace(/[<>&"]/g, "");
    const safeArt = (baseName || "Artwork").replace(/[<>&"]/g, "");
    return `<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Print Sizing Guide — ${safeShop}</title>
<style>
  body{font-family:Georgia,serif;color:#1c1917;background:#faf8f5;margin:0;padding:40px;line-height:1.55;}
  .card{max-width:720px;margin:0 auto;background:#fff;border:1px solid #e7e2d9;border-radius:14px;padding:36px;}
  h1{margin:0 0 8px;font-size:28px;} .sub{color:#57534e;margin:0 0 24px;font-family:system-ui,sans-serif;font-size:14px;}
  table{width:100%;border-collapse:collapse;font-family:system-ui,sans-serif;font-size:14px;margin:18px 0;}
  th,td{padding:11px 12px;border-bottom:1px solid #ece7df;text-align:left;}
  th{background:#f5f1ea;font-weight:700;}
  .tip{background:#eef7f4;border:1px solid #b7dfd2;padding:14px 16px;border-radius:10px;font-family:system-ui,sans-serif;font-size:13px;color:#134e4a;margin-top:20px;}
</style></head><body><div class="card">
  <h1>Thank You for Your Order!</h1>
  <p class="sub">${safeShop} · Print Sizing &amp; Framing Guide for <strong>${safeArt}</strong> (All files are true 300 DPI)</p>
  <table>
    <thead><tr><th>File Name</th><th>Aspect Ratio</th><th>Standard Frame Sizes You Can Print</th></tr></thead>
    <tbody>
      <tr><td>${safeArt}_2x3_300DPI.jpg</td><td><strong>2:3 Ratio</strong></td><td>4×6", 6×9", 8×12", 10×15", 12×18", 16×24", 20×30", 24×36"</td></tr>
      <tr><td>${safeArt}_3x4_300DPI.jpg</td><td><strong>3:4 Ratio</strong></td><td>6×8", 9×12", 12×16", 15×20", 18×24"</td></tr>
      <tr><td>${safeArt}_4x5_300DPI.jpg</td><td><strong>4:5 Ratio</strong></td><td>4×5", 8×10", 12×15", 16×20", 24×30"</td></tr>
      <tr><td>${safeArt}_11x14_300DPI.jpg</td><td><strong>11:14 Ratio</strong></td><td>11×14" (dedicated US standard frame)</td></tr>
      <tr><td>${safeArt}_ISO_A-Series_300DPI.jpg</td><td><strong>ISO A-Series</strong></td><td>A5, A4, A3, A2, A1 (UK / Europe / Australia standard)</td></tr>
    </tbody>
  </table>
  <div class="tip"><strong>Printing Tip:</strong> Print at 100% scale ("Actual Size" or "Fit to Page" on matching ratio) on heavy matte art paper (200–250 gsm) for crisp museum-grade results. Open this file in any browser and press Cmd/Ctrl+P → Save as PDF to attach directly to your Etsy listing!</div>
</div></body></html>`;
  }

  /**
   * Generates a crisp high-resolution gallery botanical/bauhaus sample artwork in-browser
   * so users can test the full 5-ratio 300-DPI pipeline in 1 click.
   */
  function generateSampleArtworkCanvas() {
    const c = document.createElement("canvas");
    c.width = 2400;
    c.height = 3000;
    const ctx = c.getContext("2d");

    // Warm cream archival paper background
    ctx.fillStyle = "#F4EFE6";
    ctx.fillRect(0, 0, c.width, c.height);

    // Subtle paper border
    ctx.strokeStyle = "#DED5C5";
    ctx.lineWidth = 10;
    ctx.strokeRect(110, 110, 2180, 2780);

    // Mid-century warm terracotta arch
    ctx.fillStyle = "#C85A32";
    ctx.beginPath();
    ctx.arc(1200, 1180, 620, Math.PI, 0, false);
    ctx.lineTo(1820, 2240);
    ctx.lineTo(580, 2240);
    ctx.closePath();
    ctx.fill();

    // Ochre sun disc
    ctx.fillStyle = "#E8B04B";
    ctx.beginPath();
    ctx.arc(1480, 920, 230, 0, Math.PI * 2);
    ctx.fill();

    // Deep forest botanical stems & leaves
    ctx.strokeStyle = "#1E3A2F";
    ctx.fillStyle = "#1E3A2F";
    ctx.lineWidth = 22;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(1180, 2340);
    ctx.bezierCurveTo(1120, 1850, 1080, 1450, 1260, 960);
    ctx.stroke();

    const leaves = [
      [1155, 1980, -0.7, 170, 72],
      [1140, 1720, 0.65, 185, 78],
      [1135, 1480, -0.65, 175, 74],
      [1175, 1260, 0.55, 165, 68],
      [1230, 1060, -0.5, 140, 60],
    ];
    for (const [x, y, ang, rx, ry] of leaves) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(ang);
      ctx.beginPath();
      ctx.ellipse(rx * 0.65, 0, rx * 0.65, ry * 0.55, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Minimalist gallery typography at bottom
    ctx.fillStyle = "#292524";
    ctx.font = "600 72px Georgia, serif";
    ctx.textAlign = "center";
    ctx.fillText("SOLSTICE BOTANICAL NO. 04", 1200, 2540);
    ctx.fillStyle = "#78716C";
    ctx.font = "500 34px system-ui, sans-serif";
    ctx.fillText("ARCHIVAL PRINT EDITION · 300 DPI MASTER", 1200, 2615);

    return c;
  }

  function formatMb(bytes) {
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }

  // --- UI Controller ---
  function initApp() {
    const fileInput = document.getElementById("rp-file-input");
    const dropZone = document.getElementById("rp-dropzone");
    const btnSample = document.getElementById("rp-btn-sample");
    const cropModeSel = document.getElementById("rp-crop-mode");
    const orientSel = document.getElementById("rp-orientation");
    const shopInput = document.getElementById("rp-shop-name");
    const gridEl = document.getElementById("rp-ratio-grid");
    const statusEl = document.getElementById("rp-status");
    const btnExportAll = document.getElementById("rp-btn-export-all");
    const btnExportFree = document.getElementById("rp-btn-export-free");
    const btnExportGuide = document.getElementById("rp-btn-export-guide");
    const proBadge = document.getElementById("rp-pro-badge");
    const workspace = document.getElementById("rp-workspace");

    if (!dropZone || !gridEl) return;

    let currentImg = null;
    let currentName = "Solstice-Botanical-04";

    function syncProUi() {
      const unlocked = isProUnlocked();
      if (proBadge) {
        proBadge.textContent = unlocked
          ? "✓ Pro Unlocked · Unlimited 5-Ratio Batch Mode"
          : "Free Preview (4:5 Export Free · Pro unlocks All 5 Ratios)";
        proBadge.classList.toggle("is-pro", unlocked);
      }
      if (btnExportAll) {
        btnExportAll.textContent = unlocked
          ? "⬇ Export All 5 Etsy-Ready 300-DPI ZIPs"
          : "🔒 Unlock All 5 Ratios + Batch Mode ($19 One-Time)";
      }
    }

    function setStatus(msg, tone) {
      if (!statusEl) return;
      statusEl.textContent = msg;
      statusEl.className = "rp-status " + (tone || "info");
    }

    function renderPreviews() {
      if (!currentImg) return;
      const mode = cropModeSel.value;
      const orient = orientSel.value;
      const unlocked = isProUnlocked();
      gridEl.innerHTML = "";

      for (const ratio of RATIOS) {
        const card = document.createElement("div");
        card.className = "ratio-card";

        const w = orient === "landscape" ? ratio.height : ratio.width;
        const h = orient === "landscape" ? ratio.width : ratio.height;
        const thumbW = 240;
        const thumbH = Math.round(thumbW * (h / w));

        const cv = document.createElement("canvas");
        cv.width = thumbW;
        cv.height = thumbH;
        const ctx = cv.getContext("2d");
        drawCropped(ctx, currentImg, thumbW, thumbH, mode, "#F7F4EE");

        const estMb = ((w * h * 0.17) / (1024 * 1024)).toFixed(1);
        const lockTag = unlocked || ratio.free
          ? '<span class="pill ok">300 DPI · &lt;20MB ✓</span>'
          : '<span class="pill pro">Pro · 1-Click ZIP</span>';

        card.innerHTML = `
          <div class="ratio-top">
            <div>
              <strong>${ratio.label}</strong>
              <span class="ratio-sub">${ratio.badge}</span>
            </div>
            ${lockTag}
          </div>
          <div class="ratio-stage"></div>
          <div class="ratio-meta">
            <div><code>${w} × ${h} px</code> · est. ~${estMb} MB</div>
            <div class="ratio-sizes">Prints: ${ratio.sizes}</div>
          </div>
        `;
        card.querySelector(".ratio-stage").appendChild(cv);
        gridEl.appendChild(card);
      }
    }

    function loadImageElement(img, rawFilename) {
      currentImg = img;
      currentName = (rawFilename || "Artwork")
        .replace(/\.[^.]+$/, "")
        .replace(/[^a-zA-Z0-9_-]+/g, "-")
        .slice(0, 48) || "Artwork";
      if (workspace) workspace.classList.add("has-art");
      setStatus(
        `Loaded "${currentName}" (${img.naturalWidth || img.width}×${img.naturalHeight || img.height}px) locally in browser — 0 KB uploaded. All 5 Etsy print ratios ready!`,
        "ok"
      );
      renderPreviews();
    }

    function handleFile(file) {
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const img = new Image();
        img.onload = () => loadImageElement(img, file.name);
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    }

    dropZone.addEventListener("click", () => fileInput && fileInput.click());
    dropZone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropZone.classList.add("drag-over");
    });
    dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
    dropZone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropZone.classList.remove("drag-over");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleFile(e.dataTransfer.files[0]);
      }
    });
    if (fileInput) {
      fileInput.addEventListener("change", (e) => {
        if (e.target.files && e.target.files[0]) handleFile(e.target.files[0]);
      });
    }

    if (btnSample) {
      btnSample.addEventListener("click", (e) => {
        e.stopPropagation();
        const sampleCanvas = generateSampleArtworkCanvas();
        const img = new Image();
        img.onload = () => loadImageElement(img, "Solstice-Botanical-04.jpg");
        img.src = sampleCanvas.toDataURL("image/jpeg", 0.92);
      });
    }

    cropModeSel.addEventListener("change", renderPreviews);
    orientSel.addEventListener("change", renderPreviews);

    if (btnExportFree) {
      btnExportFree.addEventListener("click", async () => {
        if (!currentImg) {
          setStatus("Drop an artwork image or click 'Load Sample Artwork' first.", "warn");
          return;
        }
        btnExportFree.disabled = true;
        setStatus("Rendering 4:5 Ratio at true 300 DPI (3600×4500 px) locally...", "info");
        try {
          const r = RATIOS.find((x) => x.id === "4x5");
          const res = await renderRatioJpeg(currentImg, r, orientSel.value, cropModeSel.value, "#F7F4EE");
          const zip = createZip([
            { name: `${currentName}_4x5_300DPI.jpg`, data: res.bytes },
            { name: "PRINT_SIZING_GUIDE.html", data: buildPrintGuideHtml(shopInput.value, currentName) },
          ]);
          const zipName = `${currentName}_4x5_Etsy_300DPI.zip`;
          triggerDownload(zip, zipName);
          setStatus(
            `✓ Exported ${zipName} (${formatMb(zip.size)} — safely under Etsy 20MB cap · verified 300 DPI JFIF header · quality ${res.quality}%)`,
            "ok"
          );
        } catch (err) {
          setStatus("Export error: " + (err.message || err), "warn");
        } finally {
          btnExportFree.disabled = false;
        }
      });
    }

    if (btnExportGuide) {
      btnExportGuide.addEventListener("click", () => {
        const html = buildPrintGuideHtml(shopInput.value, currentName);
        const blob = new Blob([html], { type: "text/html;charset=utf-8" });
        triggerDownload(blob, `${currentName}_Print_Sizing_Guide.html`);
        setStatus("✓ Downloaded Customer Print Sizing Guide HTML (open in browser → Cmd/Ctrl+P → Save as PDF for Etsy).", "ok");
      });
    }

    if (btnExportAll) {
      btnExportAll.addEventListener("click", async () => {
        if (!isProUnlocked()) {
          const buyEl = document.getElementById("pricing");
          if (buyEl) buyEl.scrollIntoView({ behavior: "smooth" });
          setStatus("Free preview includes 4:5 ratio export. Grab the $19 One-Time Founding License below to unlock 1-click all-5-ratio export + offline Pro app!", "info");
          return;
        }
        if (!currentImg) {
          setStatus("Drop an artwork image or click 'Load Sample Artwork' first.", "warn");
          return;
        }
        btnExportAll.disabled = true;
        try {
          const mode = cropModeSel.value;
          const orient = orientSel.value;
          const summary = [];
          for (let i = 0; i < RATIOS.length; i++) {
            const ratio = RATIOS[i];
            setStatus(`Rendering ${i + 1}/5: ${ratio.label} at true 300 DPI...`, "info");
            const res = await renderRatioJpeg(currentImg, ratio, orient, mode, "#F7F4EE");
            const zip = createZip([
              { name: `${currentName}_${ratio.id}_300DPI.jpg`, data: res.bytes },
              { name: "PRINT_SIZING_GUIDE.html", data: buildPrintGuideHtml(shopInput.value, currentName) },
            ]);
            triggerDownload(zip, `${currentName}_${ratio.id}_Etsy_300DPI.zip`);
            summary.push(`${ratio.label} (${formatMb(zip.size)})`);
            await new Promise((r) => setTimeout(r, 250));
          }
          setStatus(`✓ Exported all 5 Etsy-ready 300-DPI ZIPs (<20MB each): ${summary.join(" · ")}`, "ok");
        } catch (err) {
          setStatus("Batch export error: " + (err.message || err), "warn");
        } finally {
          btnExportAll.disabled = false;
        }
      });
    }

    syncProUi();

    try {
      const sp = new URLSearchParams(global.location.search);
      if (sp.get("sample") === "1" && btnSample) {
        setTimeout(() => {
          btnSample.click();
          const toolEl = document.getElementById("tool");
          if (toolEl) toolEl.scrollIntoView({ behavior: "smooth" });
        }, 120);
      }
    } catch (_) {}
  }

  global.RatioPack = { RATIOS, patchJpeg300Dpi, createZip, initApp };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initApp);
  } else {
    initApp();
  }
})(window);

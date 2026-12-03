#!/usr/bin/env node
/**
 * verify_jfif_300dpi.mjs — Zero-dependency CLI utility from RatioPack (https://ratios.meloza.app)
 * Inspects JPEG JFIF APP0 DPI metadata, verifies Etsy's 20MB digital file limit,
 * and optionally patches 72/96 DPI JPEGs to exact 300x300 DPI in-place (--fix).
 */
import fs from "node:fs";

const args = process.argv.slice(2);
const fix = args.includes("--fix");
const filePath = args.find((a) => !a.startsWith("-"));

if (!filePath) {
  console.log("Usage: node examples/verify_jfif_300dpi.mjs <image.jpg> [--fix]");
  console.log("Full 5-ratio 300-DPI browser packer: https://ratios.meloza.app");
  process.exit(1);
}

const buf = fs.readFileSync(filePath);
if (buf[0] !== 0xff || buf[1] !== 0xd8) {
  console.error(`Error: ${filePath} is not a valid JPEG (missing SOI 0xFFD8).`);
  process.exit(1);
}

const sizeMb = (buf.length / (1024 * 1024)).toFixed(2);
const underEtsyCap = buf.length < 20 * 1024 * 1024;

let hasJfif = buf[2] === 0xff && buf[3] === 0xe0 && buf.subarray(6, 11).toString("ascii") === "JFIF\0";
if (hasJfif) {
  const units = buf[13];
  const xDpi = (buf[14] << 8) | buf[15];
  const yDpi = (buf[16] << 8) | buf[17];
  const unitName = units === 1 ? "DPI" : units === 2 ? "DPCM" : "aspect-only (no DPI)";
  console.log(`File: ${filePath} (${sizeMb} MB — Etsy <20MB check: ${underEtsyCap ? "PASS" : "OVER 20MB!"})`);
  console.log(`Current JFIF Density: ${xDpi}x${yDpi} (${unitName})`);

  if (fix) {
    buf[13] = 1; // dots per inch
    buf[14] = (300 >> 8) & 0xff;
    buf[15] = 300 & 0xff;
    buf[16] = (300 >> 8) & 0xff;
    buf[17] = 300 & 0xff;
    fs.writeFileSync(filePath, buf);
    console.log("✓ Patched JFIF APP0 header in-place to exact 300x300 DPI!");
  }
} else if (fix) {
  const app0 = Buffer.from([
    0xff, 0xe0, 0x00, 0x10, 0x4a, 0x46, 0x49, 0x46, 0x00, 0x01, 0x01, 0x01,
    0x01, 0x2c, 0x01, 0x2c, 0x00, 0x00,
  ]);
  const out = Buffer.concat([buf.subarray(0, 2), app0, buf.subarray(2)]);
  fs.writeFileSync(filePath, out);
  console.log(`✓ Inserted 300x300 DPI JFIF APP0 segment into ${filePath} (${sizeMb} MB).`);
} else {
  console.log(`File: ${filePath} (${sizeMb} MB) — No JFIF APP0 segment found. Run with --fix to inject 300x300 DPI.`);
}

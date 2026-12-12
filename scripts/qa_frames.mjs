#!/usr/bin/env node
/**
 * Frame snapper & automated QA gate for HyperFrames 2.5D compositions.
 * Enforces all 4 hard rules before MP4 export:
 *   1. Safe-zone compliance relative to .safe-stage (scans all of #motion-comp with ancestor visibility)
 *   2. Minimum readable font size >= 36px
 *   3. No CSS filter:blur(...) inside preserve-3d (prevents Chromium 2D/3D layer snapping)
 *   4. Offline-safe: 0 console/404 errors (except optional missing input.mp4 in demo mode) & 0 external CDN requests
 *
 * Also supports HTTP Range (206 Partial Content) for accurate <video> seeking.
 * Usage:
 *   node qa_frames.mjs index.html [--out qa_frames] [--steps 6] [--min-font 36]
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import http from "node:http";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);

function loadPlaywright() {
  const candidates = ["playwright", "playwright-core"];
  const npxDir = path.join(os.homedir(), ".npm", "_npx");
  if (fs.existsSync(npxDir)) {
    for (const entry of fs.readdirSync(npxDir)) {
      candidates.push(path.join(npxDir, entry, "node_modules", "playwright-core"));
      candidates.push(path.join(npxDir, entry, "node_modules", "playwright"));
    }
  }
  for (const mod of candidates) {
    try {
      return require(mod);
    } catch {}
  }
  throw new Error("Playwright not found. Run `npm install` inside your project folder first.");
}

function findChromeBinary() {
  const localAppData = process.env.LOCALAPPDATA || "";
  const programFiles = process.env.PROGRAMFILES || "C:\\Program Files";
  const programFilesX86 = process.env["PROGRAMFILES(X86)"] || "C:\\Program Files (x86)";

  const bins = [
    process.env.CHROME_BIN,
    // macOS
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    // Linux
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    // Windows
    path.join(programFiles, "Google", "Chrome", "Application", "chrome.exe"),
    path.join(programFilesX86, "Google", "Chrome", "Application", "chrome.exe"),
    localAppData ? path.join(localAppData, "Google", "Chrome", "Application", "chrome.exe") : "",
    path.join(programFiles, "Microsoft", "Edge", "Application", "msedge.exe"),
    path.join(programFilesX86, "Microsoft", "Edge", "Application", "msedge.exe"),
  ].filter(Boolean);

  for (const b of bins) {
    if (fs.existsSync(b)) return b;
  }
  return undefined;
}

function parseArgs(argv) {
  const args = { file: null, out: "qa_frames", steps: 6, minFont: 36 };
  for (let i = 2; i < argv.length; i++) {
    if (argv[i] === "--out" && argv[i + 1]) args.out = argv[++i];
    else if (argv[i] === "--steps" && argv[i + 1]) args.steps = Number(argv[++i]);
    else if (argv[i] === "--min-font" && argv[i + 1]) args.minFont = Number(argv[++i]);
    else if (!args.file) args.file = argv[i];
  }
  if (!args.file) {
    console.error("Usage: node qa_frames.mjs <path/to/index.html> [--out qa_frames] [--steps 6] [--min-font 36]");
    process.exit(1);
  }
  return args;
}

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".mp4": "video/mp4",
};

function startStaticServer(rootDir) {
  const resolvedRoot = path.resolve(rootDir);
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const cleanUrl = decodeURIComponent((req.url || "/").split("?")[0]);
      const rel = cleanUrl === "/" ? "index.html" : cleanUrl.replace(/^\/+/, "");
      const filePath = path.resolve(resolvedRoot, rel);

      if (!filePath.startsWith(resolvedRoot + path.sep) && filePath !== resolvedRoot) {
        res.writeHead(403);
        res.end("Forbidden");
        return;
      }
      if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }

      const stat = fs.statSync(filePath);
      const ext = path.extname(filePath).toLowerCase();
      const contentType = MIME[ext] || "application/octet-stream";

      const range = req.headers.range;
      if (range) {
        const parts = range.replace(/bytes=/, "").split("-");
        const start = parseInt(parts[0], 10);
        const end = parts[1] ? parseInt(parts[1], 10) : stat.size - 1;
        if (Number.isNaN(start) || start >= stat.size || end >= stat.size) {
          res.writeHead(416, { "Content-Range": `bytes */${stat.size}` });
          res.end();
          return;
        }
        res.writeHead(206, {
          "Content-Range": `bytes ${start}-${end}/${stat.size}`,
          "Accept-Ranges": "bytes",
          "Content-Length": end - start + 1,
          "Content-Type": contentType,
        });
        fs.createReadStream(filePath, { start, end }).pipe(res);
      } else {
        res.writeHead(200, {
          "Accept-Ranges": "bytes",
          "Content-Length": stat.size,
          "Content-Type": contentType,
        });
        fs.createReadStream(filePath).pipe(res);
      }
    });
    server.listen(0, "127.0.0.1", () => resolve({ server, port: server.address().port }));
  });
}

async function main() {
  const { file, out, steps, minFont } = parseArgs(process.argv);
  const absFile = path.resolve(file);
  const rootDir = path.dirname(absFile);
  const outDir = path.resolve(rootDir, out);
  fs.mkdirSync(outDir, { recursive: true });

  const pw = loadPlaywright();
  const { server, port } = await startStaticServer(rootDir);
  const executablePath = findChromeBinary();
  if (!executablePath) {
    throw new Error("Chrome/Chromium not found. Install Google Chrome/Edge or set CHROME_BIN.");
  }
  const browser = await pw.chromium.launch({ headless: true, executablePath });

  const consoleErrors = [];
  const failedAssets = [];
  const externalRequests = [];
  const hasInputVideo = fs.existsSync(path.join(rootDir, "input.mp4"));
  const originPrefix = `http://127.0.0.1:${port}/`;

  try {
    const page = await browser.newPage();

    page.on("request", (req) => {
      const url = req.url();
      if (!url.startsWith(originPrefix) && !url.startsWith("data:") && !url.startsWith("blob:")) {
        externalRequests.push(url);
      }
    });

    page.on("response", (res) => {
      if (res.status() >= 400) {
        const url = res.url();
        const isOptionalDemoVideo = !hasInputVideo && url.endsWith("/input.mp4");
        if (!isOptionalDemoVideo) {
          failedAssets.push(`${res.status()} ${url}`);
        }
      }
    });

    page.on("console", (msg) => {
      if (msg.type() === "error") {
        const text = msg.text();
        // HTTP 4xx/5xx failures are tracked precisely with full URLs in failedAssets above
        if (text.startsWith("Failed to load resource:")) return;
        consoleErrors.push(text);
      }
    });
    page.on("pageerror", (err) => consoleErrors.push(String(err)));

    await page.goto(`${originPrefix}${path.basename(absFile)}`, { waitUntil: "load" });

    const meta = await page.evaluate(() => {
      const el = document.getElementById("main-composition");
      return {
        width: Number(el?.dataset.width || 1080),
        height: Number(el?.dataset.height || 1920),
        duration: Number(el?.dataset.duration || 6),
      };
    });

    await page.setViewportSize({ width: meta.width, height: meta.height });

    const report = [];
    let totalSafeViolations = 0;
    let totalFontViolations = 0;
    let totalBlur3DViolations = 0;

    for (let i = 0; i < steps; i++) {
      const ratio = steps === 1 ? 0 : i / (steps - 1);
      const t = Number((ratio * meta.duration * 0.96).toFixed(2));

      const stats = await page.evaluate(
        async ({ sec, minFontPx }) => {
          const tls = window.__timelines || {};
          Object.values(tls).forEach((tl) => tl && typeof tl.seek === "function" && tl.seek(sec, false));
          const video = document.querySelector("video");
          if (video && !video.classList.contains("is-missing") && Number.isFinite(video.duration)) {
            video.currentTime = Math.min(sec, Math.max(0, video.duration - 0.05));
          }
          await new Promise((r) => setTimeout(r, 60));

          const isEffectivelyVisible = (el) => {
            let cur = el;
            while (cur && cur.nodeType === 1) {
              const st = getComputedStyle(cur);
              if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity) < 0.1) {
                return false;
              }
              cur = cur.parentElement;
            }
            return true;
          };

          const hasPreserve3DAncestor = (el) => {
            let cur = el.parentElement;
            while (cur && cur.nodeType === 1) {
              if (getComputedStyle(cur).transformStyle === "preserve-3d") return true;
              cur = cur.parentElement;
            }
            return false;
          };

          const motionRoot = document.getElementById("motion-comp") || document.body;
          const stage = document.querySelector(".safe-stage");
          const sr = stage
            ? stage.getBoundingClientRect()
            : { left: 0, top: 0, right: window.innerWidth, bottom: window.innerHeight };

          let outOfSafeZone = 0;
          let smallText = 0;
          let blurIn3D = 0;

          for (const node of motionRoot.querySelectorAll("*")) {
            if (!isEffectivelyVisible(node)) continue;
            const st = getComputedStyle(node);
            const r = node.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) continue;

            if (st.filter && st.filter.includes("blur(") && hasPreserve3DAncestor(node)) {
              blurIn3D++;
            }

            const hasDirectText = Array.from(node.childNodes).some((c) => c.nodeType === 3 && c.textContent.trim());
            if (hasDirectText) {
              if (
                r.left < sr.left - 4 ||
                r.right > sr.right + 4 ||
                r.top < sr.top - 4 ||
                r.bottom > sr.bottom + 4
              ) {
                outOfSafeZone++;
              }
              if (parseFloat(st.fontSize) < minFontPx) smallText++;
            }
          }
          return { sec, outOfSafeZone, smallText, blurIn3D };
        },
        { sec: t, minFontPx: minFont }
      );

      totalSafeViolations += stats.outOfSafeZone;
      totalFontViolations += stats.smallText;
      totalBlur3DViolations += stats.blurIn3D;
      const framePath = path.join(outDir, `frame_${String(i + 1).padStart(2, "0")}_${t}s.png`);
      await page.screenshot({ path: framePath });
      report.push({ ...stats, file: path.basename(framePath) });
    }

    const passed =
      consoleErrors.length === 0 &&
      failedAssets.length === 0 &&
      externalRequests.length === 0 &&
      totalSafeViolations === 0 &&
      totalFontViolations === 0 &&
      totalBlur3DViolations === 0;

    console.log(
      JSON.stringify(
        { status: passed ? "PASS" : "FAIL", meta, consoleErrors, failedAssets, externalRequests, frames: report },
        null,
        2
      )
    );
    if (!passed) process.exitCode = 1;
  } finally {
    await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});

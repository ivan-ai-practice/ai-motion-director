#!/usr/bin/env node
/**
 * HyperFrames-Native QA Gate (`npm run qa` / `node qa_frames.mjs`)
 * Runs official `hyperframes check --snapshots --at-transitions --json`,
 * prints a concise 7-layer verdict (lint, runtime, layout/safe-zones, motion assertions,
 * WCAG contrast, craft holds, native audio), and copies transition snapshots into `qa_frames/`
 * for the independent Critic Agent.
 */

import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

const cwd = process.cwd();
const outDir = path.join(cwd, "qa_frames");
const hfPkg = process.env.HYPERFRAMES_CLI || "hyperframes@0.9.102";

console.log(`Running HyperFrames official check (${hfPkg}) in ${cwd}...`);

const run = spawnSync("npx", ["--yes", hfPkg, "check", "--snapshots", "--at-transitions", "--json"], {
  cwd,
  encoding: "utf8",
  maxBuffer: 25 * 1024 * 1024,
});

const checksDir = path.join(cwd, ".hyperframes", "artifacts", "checks");
let report = null;
if (fs.existsSync(checksDir)) {
  const files = fs.readdirSync(checksDir).filter((f) => f.endsWith(".json")).sort();
  if (files.length) {
    report = JSON.parse(fs.readFileSync(path.join(checksDir, files[files.length - 1]), "utf8"));
  }
}

if (!report) {
  console.error("Failed to read HyperFrames check report.");
  console.error(run.stderr || run.stdout);
  process.exit(run.status || 1);
}

// Copy transition snapshots into qa_frames/ for easy inspection by Critic Agent
fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });
const snaps = report.snapshots?.files || [];
snaps.forEach((rel, idx) => {
  const abs = path.isAbsolute(rel) ? rel : path.join(cwd, rel);
  if (fs.existsSync(abs)) {
    fs.copyFileSync(abs, path.join(outDir, `frame_${String(idx + 1).padStart(2, "0")}.png`));
  }
});

const summary = {
  status: report.ok ? "PASS" : "FAIL",
  snapshotsExported: fs.readdirSync(outDir).length,
  gates: {},
};

for (const key of ["lint", "runtime", "layout", "motion", "contrast", "craft", "audio"]) {
  const g = report[key];
  if (!g) continue;
  summary.gates[key] = {
    ok: g.ok,
    errors: g.errorCount ?? 0,
    warnings: g.warningCount ?? 0,
  };
}

console.log(JSON.stringify(summary, null, 2));
if (!report.ok) {
  process.exit(1);
}

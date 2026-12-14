#!/usr/bin/env node
/**
 * Автоподмешивание микро-SFX по sfx_cues.json в готовый MP4 через FFmpeg.
 *
 * Использование:
 *   node tools/motion_sfx_mix.mjs <input.mp4> <sfx_cues.json> [--out <output.mp4>] [--sfx-dir <dir>] [--master-gain <0.0..1.0>]
 *
 * Формат sfx_cues.json:
 *   [ { "time": 1.25, "sound": "whoosh", "gain": 0.9 }, ... ]
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

function parseArgs(argv) {
  const args = {
    input: null,
    cues: null,
    out: null,
    sfxDir: path.resolve("motion/library/core/sfx"),
    masterGain: 0.85,
    lufs: null,
  };
  const pos = [];
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--out" && argv[i + 1]) args.out = argv[++i];
    else if (a === "--sfx-dir" && argv[i + 1]) args.sfxDir = path.resolve(argv[++i]);
    else if (a === "--master-gain" && argv[i + 1]) args.masterGain = Number(argv[++i]);
    else if (a === "--lufs" && argv[i + 1]) args.lufs = Number(argv[++i]);
    else if (!a.startsWith("--")) pos.push(a);
  }
  args.input = pos[0] ? path.resolve(pos[0]) : null;
  args.cues = pos[1] ? path.resolve(pos[1]) : null;
  if (!args.input || !args.cues) {
    console.error("Использование: node tools/motion_sfx_mix.mjs <input.mp4> <sfx_cues.json> [--out <output.mp4>]");
    process.exit(2);
  }
  if (!args.out) {
    const parsed = path.parse(args.input);
    args.out = path.join(parsed.dir, `${parsed.name}_sfx${parsed.ext}`);
  } else {
    args.out = path.resolve(args.out);
  }
  return args;
}

function hasAudioStream(videoPath) {
  const out = execFileSync(
    "ffprobe",
    ["-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", videoPath],
    { encoding: "utf-8" }
  ).trim();
  return out.length > 0;
}

function resolveSoundFile(sfxDir, soundName) {
  if (!soundName) return null;
  const clean = String(soundName).trim().replace(/\.(wav|mp3|m4a|ogg)$/i, "");
  for (const ext of [".wav", ".mp3", ".m4a", ".ogg"]) {
    const p = path.join(sfxDir, `${clean}${ext}`);
    if (fs.existsSync(p)) return p;
  }
  return null;
}

function main() {
  const args = parseArgs(process.argv);
  if (!fs.existsSync(args.input)) throw new Error(`Видео не найдено: ${args.input}`);
  if (!fs.existsSync(args.cues)) throw new Error(`Файл меток не найден: ${args.cues}`);

  const rawCues = JSON.parse(fs.readFileSync(args.cues, "utf-8"));
  const cues = Array.isArray(rawCues) ? rawCues : rawCues.cues || [];
  const validCues = [];

  for (const c of cues) {
    const soundFile = resolveSoundFile(args.sfxDir, c.sound);
    if (!soundFile) {
      console.warn(`[sfx] Пропуск неизвестного звука: ${c.sound}`);
      continue;
    }
    validCues.push({
      timeMs: Math.max(0, Math.round((Number(c.time) || 0) * 1000)),
      gain: (Number(c.gain) || 1.0) * args.masterGain,
      file: soundFile,
      sound: c.sound,
    });
  }

  if (validCues.length === 0) {
    console.log("Нет валидных SFX-меток — копируем исходник без изменений.");
    fs.copyFileSync(args.input, args.out);
    return;
  }

  const videoHasAudio = hasAudioStream(args.input);
  const ffArgs = ["-y", "-i", args.input];
  for (const c of validCues) ffArgs.push("-i", c.file);

  const filters = [];
  const mixInputs = [];

  if (videoHasAudio) {
    filters.push("[0:a]aresample=48000,aformat=channel_layouts=stereo[a_orig]");
    mixInputs.push("[a_orig]");
  }

  validCues.forEach((c, idx) => {
    const inIdx = idx + 1;
    filters.push(
      `[${inIdx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=${c.gain.toFixed(3)},adelay=${c.timeMs}|${c.timeMs}[s${idx}]`
    );
    mixInputs.push(`[s${idx}]`);
  });

  // loudnorm применяем ТОЛЬКО если в видео уже есть исходная аудиодорожка (речь/голос) и задан --lufs.
  // На голых SFX без голоса (videoHasAudio === false) loudnorm поверх apad взрывает тихие клики — держим чистый микс + мягкий alimiter.
  const applyLoudnorm = videoHasAudio && Number.isFinite(args.lufs);
  const normFilter = applyLoudnorm ? `,loudnorm=I=${args.lufs}:TP=-1.5:LRA=11` : "";
  filters.push(
    `${mixInputs.join("")}amix=inputs=${mixInputs.length}:duration=${videoHasAudio ? "first" : "longest"}:normalize=0,apad${normFilter},aresample=48000,alimiter=limit=0.89:level=false:attack=5:release=50[a_out]`
  );

  ffArgs.push(
    "-filter_complex",
    filters.join(";"),
    "-map",
    "0:v:0",
    "-map",
    "[a_out]",
    "-c:v",
    "copy",
    "-c:a",
    "aac",
    "-ar",
    "48000",
    "-b:a",
    "256k",
    "-shortest",
    args.out
  );

  execFileSync("ffmpeg", ffArgs, { stdio: "pipe" });
  console.log(
    JSON.stringify(
      {
        ok: true,
        output: args.out,
        mixed_cues: validCues.length,
        video_has_audio: videoHasAudio,
        loudnorm_applied: applyLoudnorm,
      },
      null,
      2
    )
  );
}

main();

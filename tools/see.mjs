#!/usr/bin/env node
/**
 * tools/see.mjs — eyes on the game, and on any image in this repo.
 *
 * Two jobs:
 *   1. Capture the running game (canvas only) into .screenshots/<name>.jpg,
 *      sized so `read_files` will actually attach it (under ~768 KB).
 *   2. Re-encode any local image — sprite boards, mockups, references — down to
 *      something attachable: `--image assets_source/jack_bike.jpg`.
 *
 * The dev server is started automatically if it is not already running.
 *
 * Usage:
 *   node tools/see.mjs bike                     # level 3 chase
 *   node tools/see.mjs play                     # gameplay, level 1
 *   node tools/see.mjs title                    # start screen
 *   node tools/see.mjs props --preset bike --zoom 300,430,760,290
 *   node tools/see.mjs shot --setup "startLevel(5)" --preset play
 *   node tools/see.mjs image assets_source/jack_bike.jpg --width 1600
 *
 *   # several frames from one browser boot (cheap: no reload between shots)
 *   node tools/see.mjs bike --preset bike \
 *     --shot "bike-idle::" \
 *     --shot "bike-fire::keys['z']=true" \
 *     --shot "bike-fire2::" --wait 120
 *
 *   # six animation frames composited into one contact sheet
 *   node tools/see.mjs anim --preset bike --wait 80 --sheet \
 *     --shot "a::" --shot "b::" --shot "c::" --shot "d::" --shot "e::" --shot "f::"
 *
 * Flags:
 *   --preset title|play|bike   what to boot into (default: play)
 *   --shot   "name::<js>"      extra frame; <js> runs before the capture, may be empty
 *   --image  <path>            re-encode a local image instead of driving the game
 *   --sheet                    also composite the shots into <name>-sheet.jpg
 *   --cols   <n>               columns in that sheet (default 3)
 *   --setup  "<js>"            script evaluated once after boot
 *   --wait   <ms>              settle time before each shot (default 900)
 *   --zoom   x,y,w,h           crop in canvas pixels (game space), 1:1
 *   --width  <px>              output width (default 1400); raise for sprite boards
 *   --url    <url>             page to load (default: local 8124)
 *   --no-server                don't auto-start the dev server
 *   --headed                   watch it happen instead of headless
 *   --page                     capture a normal web page, not the game canvas
 *   --vw   <px>                viewport width in page mode (default 1440)
 *   --height <px>              viewport height in page mode (default 900)
 *   --scroll <px|selector>     scroll before the first capture
 *
 *   # any other local site
 *   node tools/see.mjs lab --page --url http://127.0.0.1:5173/ --scroll "#timeline"
 *   node tools/see.mjs lab --page --url http://127.0.0.1:5173/ \
 *     --shot "top::window.scrollTo(0,0)" --shot "ease::document.querySelector('#easing').scrollIntoView()"
 *
 * Read the result back with read_files to actually look at it.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { ensureServer, openPage, sleep, toReadableJpeg } from "./cdp.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT_DIR = path.join(ROOT, ".screenshots");

const argv = process.argv.slice(2);
const has = (n) => argv.includes(`--${n}`);
const opt = (n, d = null) => {
  const i = argv.indexOf(`--${n}`);
  return i >= 0 && argv[i + 1] && !argv[i + 1].startsWith("--") ? argv[i + 1] : d;
};
const all = (n) => {
  const out = [];
  argv.forEach((a, i) => {
    if (a === `--${n}` && argv[i + 1] && !argv[i + 1].startsWith("--")) out.push(argv[i + 1]);
  });
  return out;
};

const name = argv[0] && !argv[0].startsWith("--") ? argv[0] : opt("name", "shot");
const preset = opt("preset", "play");
const setup = opt("setup", "");
const imagePath = opt("image", "");
const settle = Number(opt("wait", "900"));
const outWidth = Number(opt("width", "1400"));
const url = opt("url", "http://127.0.0.1:8124/index.html");
const serverPort = Number(new URL(url).port || 80);
const zoom = (opt("zoom", "") || "").split(",").map(Number);
const headed = has("headed");
const pageMode = has("page");
const viewportWidth = Number(opt("vw", "1440"));
const viewportHeight = Number(opt("height", "900"));
const scrollTo = opt("scroll", "");
const waitForSelector = opt("wait-for", "");

/** Re-encode a local image, no browser involved. */
function imageMode() {
  if (!fs.existsSync(imagePath)) throw new Error(`no such image: ${imagePath}`);
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const dest = path.join(OUT_DIR, `${name}.jpg`);
  const meta = toReadableJpeg(imagePath, dest, outWidth);
  console.log(
    JSON.stringify(
      {
        image: path.relative(ROOT, dest),
        from: path.relative(ROOT, imagePath) || imagePath,
        size: `${Math.round(meta.width)}px / ${Math.round(meta.bytes / 1024)} KB`,
      },
      null,
      2,
    ),
  );
}

async function bootGame(page) {
  await page.waitFor("document.readyState === 'complete'", 30000, "page load");
  if (preset === "title") return;

  await page.waitFor("typeof startGame === 'function'", 20000, "game script");
  await page.evaluate("startGame()");
  await page.waitFor(
    "typeof player !== 'undefined' && !!player",
    180000,
    "assets loaded",
  );
  await page.evaluate("if (typeof skipCutscene === 'function') skipCutscene()");
  await page.waitFor("gameState === 'playing'", 20000, "playing");

  if (preset === "bike") {
    await page.evaluate("if (typeof initLevel3Bike === 'function') initLevel3Bike()");
    await sleep(1200);
  }
}

async function capture(page, label) {
  if (pageMode) {
    // No clip: a clip is resolved in document coordinates, which crops away
    // everything once the page is scrolled and leaves sticky elements behind.
    const png = await page.screenshot();
    fs.mkdirSync(OUT_DIR, { recursive: true });
    const tmp = path.join(OUT_DIR, `${label}.png`);
    const dest = path.join(OUT_DIR, `${label}.jpg`);
    fs.writeFileSync(tmp, png);
    const meta = toReadableJpeg(tmp, dest, outWidth);
    fs.rmSync(tmp, { force: true });
    return {
      shot: path.relative(ROOT, dest),
      size: `${Math.round(meta.width)}px / ${Math.round(meta.bytes / 1024)} KB`,
    };
  }

  const rect = await page.evaluate(`(() => {
    const c = document.querySelector('canvas');
    if (!c) return null;
    const r = c.getBoundingClientRect();
    return { x: r.x, y: r.y, w: r.width, h: r.height, cw: c.width, ch: c.height };
  })()`);
  if (!rect) throw new Error("no canvas found");

  let clip = { x: rect.x, y: rect.y, width: rect.w, height: rect.h, scale: 1 };
  if (zoom.length === 4 && zoom.every(Number.isFinite) && zoom[2] > 0) {
    const sx = rect.w / rect.cw;
    const sy = rect.h / rect.ch;
    clip = {
      x: rect.x + zoom[0] * sx,
      y: rect.y + zoom[1] * sy,
      width: zoom[2] * sx,
      height: zoom[3] * sy,
      scale: Math.max(1, Math.round(1 / Math.max(sx, sy))),
    };
  }

  const png = await page.screenshot(clip);
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const tmp = path.join(OUT_DIR, `${label}.png`);
  const dest = path.join(OUT_DIR, `${label}.jpg`);
  fs.writeFileSync(tmp, png);
  const meta = toReadableJpeg(tmp, dest, outWidth);
  fs.rmSync(tmp, { force: true });
  return {
    shot: path.relative(ROOT, dest),
    size: `${Math.round(meta.width)}px / ${Math.round(meta.bytes / 1024)} KB`,
  };
}

(async () => {
  try {
    if (imagePath) {
      imageMode();
      return;
    }

    if (!has("no-server")) await ensureServer(serverPort, ROOT);

    const specs = all("shot").map((raw) => {
      const i = raw.indexOf("::");
      return i < 0
        ? { label: raw.trim(), js: "" }
        : { label: raw.slice(0, i).trim(), js: raw.slice(i + 2).trim() };
    });
    if (specs.length === 0) specs.push({ label: name, js: "" });

    const page = await openPage({
      url,
      headed,
      width: pageMode ? viewportWidth : 1920,
      height: pageMode ? viewportHeight : 900,
    });
    try {
      if (!pageMode) await bootGame(page);
      if (pageMode) {
        await page.waitFor("document.readyState === 'complete'", 30000, "page load");
        if (waitForSelector) {
          await page.waitFor(
            `!!document.querySelector(${JSON.stringify(waitForSelector)})`,
            15000,
            waitForSelector,
          );
        }
        await sleep(500);
      }
      if (setup) {
        await page.evaluate(setup);
        await sleep(200);
      }
      if (scrollTo) {
        await page.evaluate(`(() => {
          const s = ${JSON.stringify(scrollTo)};
          const n = Number(s);
          if (s !== "" && !Number.isNaN(n)) window.scrollTo(0, n);
          else document.querySelector(s)?.scrollIntoView({ block: "start" });
        })()`);
        await sleep(800);
      }

      const shots = [];
      for (const spec of specs) {
        if (spec.js) await page.evaluate(spec.js);
        await sleep(settle);
        shots.push(await capture(page, spec.label));
      }

      let sheet = null;
      if (has("sheet") && shots.length > 1) {
        const cols = Number(opt("cols", "3"));
        const raw = path.join(OUT_DIR, `${name}-sheet-raw.jpg`);
        execFileSync(
          "python3",
          [
            path.join(ROOT, "tools", "sheet.py"),
            raw,
            String(cols),
            ...shots.map((s) => path.join(ROOT, s.shot)),
          ],
          {
            env: { ...process.env, PYTHONPATH: path.join(ROOT, ".tools", "pillow") },
            stdio: "ignore",
          },
        );
        const dest = path.join(OUT_DIR, `${name}-sheet.jpg`);
        const meta = toReadableJpeg(raw, dest, outWidth);
        fs.rmSync(raw, { force: true });
        sheet = {
          sheet: path.relative(ROOT, dest),
          size: `${Math.round(meta.width)}px / ${Math.round(meta.bytes / 1024)} KB`,
        };
      }

      console.log(
        JSON.stringify(
          { preset, shots, ...(sheet ? { sheet } : {}), errors: page.errors.slice(-6) },
          null,
          2,
        ),
      );
      if (page.errors.length) process.exitCode = 1;
    } finally {
      await page.close();
    }
  } catch (err) {
    console.error("FAIL", err.message);
    process.exitCode = 1;
  }
})();
